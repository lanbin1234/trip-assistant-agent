from __future__ import annotations

import asyncio
import json
import uuid
from typing import Any, Awaitable, Callable

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.tool_agent_models import AgentRunResult
from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.models.travel import TransportOption, TravelPlan, TripPlanResponse, TripRequestInput
from app.schemas.trip import TripRequestHistoryItem, TripRequestHistoryResponse
from app.services.agent_plan_mapper import AgentPlanMapper
from app.services.agent_service import AgentService
from app.services.mcp_parsers import (
    parse_food_text_to_candidates,
    parse_hotel_text_to_candidates,
    parse_interline_transport_options,
    parse_poi_text_to_candidates,
    parse_ticket_list,
    parse_transport_options,
    parse_weather_payload,
    parse_weather_text,
)
from app.services.parser_service import RequestParserService
from app.storage.cache import RedisCache
from app.storage.repository import TripRepository


logger = get_logger(__name__)


def _generate_request_id(prefix: str = "req") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _generate_session_id() -> str:
    return f"session_{uuid.uuid4().hex[:12]}"


class TripPlanningService:
    def __init__(
        self,
        *,
        session: AsyncSession,
        agent_service: AgentService,
        parser: RequestParserService,
    ) -> None:
        self.session = session
        self.agent_service = agent_service
        self.parser = parser
        self.repository = TripRepository(session)
        self.cache = RedisCache()

    async def plan_trip(self, payload: TripRequestInput) -> TripPlanResponse:
        if not payload.session_id:
            payload.session_id = _generate_session_id()
        if not payload.request_id:
            payload.request_id = _generate_request_id()

        warnings: list[str] = []
        errors: list[str] = []
        module_status: dict[str, Any] = {}

        transport_prompt = self._build_transport_query(payload)
        weather_prompt = self._build_weather_query(payload)
        poi_prompt = self._build_poi_query(payload)
        hotel_prompt = self._build_hotel_query(payload)
        food_prompt = self._build_food_query(payload)

        # MCP-backed agents are executed sequentially here because the upstream
        # remote tool sessions have shown poor stability when several agents
        # reuse MCP tool objects concurrently in the same request.
        transport_run = await self._run_domain_agent(
            label="transport",
            runner=lambda: self.agent_service.run_transport_agent(transport_prompt),
            warnings=warnings,
            module_status=module_status,
        )
        weather_run = await self._run_domain_agent(
            label="weather",
            runner=lambda: self.agent_service.run_weather_agent(weather_prompt),
            warnings=warnings,
            module_status=module_status,
        )
        poi_run = await self._run_domain_agent(
            label="poi",
            runner=lambda: self.agent_service.run_poi_agent(poi_prompt),
            warnings=warnings,
            module_status=module_status,
        )
        hotel_run = await self._run_domain_agent(
            label="hotel",
            runner=lambda: self.agent_service.run_hotel_agent(hotel_prompt),
            warnings=warnings,
            module_status=module_status,
        )
        food_run = await self._run_optional_agent(
            label="food",
            runner=lambda: self.agent_service.run_food_agent(food_prompt),
            warnings=warnings,
            module_status=module_status,
        )

        transport_options = self._parse_transport_run(transport_run) if transport_run else []
        weather_info = self._parse_weather_run(weather_run, payload.departure_date, payload.days) if weather_run else {}
        poi_candidates = self._parse_poi_run(poi_run, payload.destination) if poi_run else []
        hotel_candidates = self._parse_hotel_run(hotel_run) if hotel_run else []
        food_candidates = self._parse_food_run(food_run) if food_run else []

        def should_preserve_failure(label: str) -> bool:
            status = (module_status.get(label) or {}).get("status")
            return status in {"failed", "timeout", "unavailable"}

        if transport_options:
            module_status["transport"] = {"status": "ok", "count": len(transport_options)}
        elif not should_preserve_failure("transport"):
            module_status["transport"] = {"status": "no_result", "message": "未查询到可用交通方案"}
            warnings.append("交通模块未查询到可用结果。")

        weather_daily = len(weather_info.get("daily") or []) if isinstance(weather_info, dict) else 0
        if weather_info and (weather_daily or weather_info.get("summary")):
            if weather_info.get("exact_match", True):
                module_status["weather"] = {"status": "ok", "count": weather_daily}
            else:
                module_status["weather"] = {
                    "status": "partial",
                    "count": weather_daily,
                    "message": "目标日期未完整覆盖，已提供最近可用天气参考",
                }
            if not weather_info.get("exact_match", True):
                warnings.append("天气模块只返回了摘要，没有完整逐日结果。")
        elif not should_preserve_failure("weather"):
            module_status["weather"] = {"status": "no_result", "message": "未查询到对应日期天气"}
            warnings.append("天气模块未查询到对应日期结果。")

        if poi_candidates:
            module_status["poi"] = {"status": "ok", "count": len(poi_candidates)}
        elif not should_preserve_failure("poi"):
            module_status["poi"] = {"status": "no_result", "message": "未查询到可用景点"}
            warnings.append("景点模块未查询到可用结果。")

        if hotel_candidates:
            module_status["hotel"] = {"status": "ok", "count": len(hotel_candidates)}
        elif not should_preserve_failure("hotel"):
            module_status["hotel"] = {"status": "no_result", "message": "未查询到可用酒店"}
            warnings.append("酒店模块未查询到可用结果。")

        if food_candidates:
            module_status["food"] = {"status": "ok", "count": len(food_candidates)}
        elif not should_preserve_failure("food"):
            module_status["food"] = {"status": "no_result", "message": "未查询到明确美食结果"}

        planner_payload = {
            "trip_request": payload.model_dump(),
            "transport_agent": self._agent_payload(transport_run),
            "weather_agent": self._agent_payload(weather_run),
            "poi_agent": self._agent_payload(poi_run),
            "hotel_agent": self._agent_payload(hotel_run),
            "food_agent": self._agent_payload(food_run),
            "parsed_transport_options": [item.model_dump() for item in transport_options],
            "parsed_weather": weather_info,
            "parsed_pois": [item.model_dump() for item in poi_candidates],
            "parsed_hotels": [item.model_dump() for item in hotel_candidates],
            "parsed_foods": [item.model_dump() for item in food_candidates],
            "constraints": {
                "max_days_supported_well": 3,
                "must_use_real_results_only": True,
                "single_plan_only": True,
                "budget_is_soft_constraint": True,
            },
            "planner_instruction": (
                "请基于以上真实 agent 查询结果生成一套结构化旅游方案。"
                "不要编造事实。"
                "如果首日到达较晚，请自动压缩首日安排。"
                "如果真实景点数量不足，请延长已有景点停留时间，而不是新增虚构景点。"
                "如果某个模块没有真实结果，就保留为空。"
            ),
        }

        structured_plan = await self.agent_service.build_structured_plan(planner_payload)
        plans: list[TravelPlan] = []
        recommended_plan_type = ""
        recommended_reason = ""

        if structured_plan and structured_plan.plan:
            plan = AgentPlanMapper.to_travel_plan(
                payload=payload,
                planner_result=structured_plan,
                transport_options=transport_options,
                poi_candidates=poi_candidates,
                hotel_candidates=hotel_candidates,
                food_candidates=food_candidates,
                weather_info=weather_info,
            )
            if plan is not None:
                if not poi_candidates:
                    plan = AgentPlanMapper.sanitize_when_no_poi(
                        plan,
                        has_transport=bool(transport_options),
                        has_hotel=bool(hotel_candidates),
                        has_food=bool(food_candidates),
                    )
                plans = [plan]
                recommended_plan_type = structured_plan.recommended_plan_type or plan.plan_type
                recommended_reason = plan.recommend_reason or structured_plan.recommended_reason or ""
        else:
            errors.append("planner_agent 未成功生成结构化旅游方案。")

        status = "success" if plans else "insufficient_data"
        api_response = TripPlanResponse(
            status=status,
            request_id=payload.request_id,
            session_id=payload.session_id,
            recommended_plan_type=recommended_plan_type,
            recommended_reason=recommended_reason,
            plans=plans,
            warnings=list(dict.fromkeys(warnings)),
            errors=errors,
            module_status=module_status,
            raw=planner_payload,
        )

        try:
            await self._persist(payload=payload, response=api_response)
        except Exception as exc:
            logger.exception("Persist trip result failed for request %s: %s", payload.request_id, exc)
            await self.session.rollback()
            api_response.warnings.append("方案已生成，但保存历史记录失败，本次结果仍可正常查看。")

        try:
            await self.cache.set_json(
                f"trip:session:{payload.session_id}",
                {
                    "request_id": payload.request_id,
                    "normalized_request": payload.model_dump(),
                    "recommended_plan_type": api_response.recommended_plan_type,
                    "recommended_reason": api_response.recommended_reason,
                    "context_summary": api_response.recommended_reason,
                },
            )
        except Exception as exc:
            logger.warning("Cache trip context failed for request %s: %s", payload.request_id, exc)

        return api_response

    async def replan_trip(self, *, session_id: str, request_id: str, instruction: str) -> TripPlanResponse:
        request_record = await self.repository.get_trip_request_by_id(request_id)
        if request_record is None:
            raise NotFoundError(code="request_not_found", message="request not found", status_code=404)

        payload = TripRequestInput(
            origin=request_record.origin,
            destination=request_record.destination,
            departure_date=request_record.departure_date,
            days=request_record.days,
            budget=request_record.budget,
            preferences=self._parse_preferences_json(request_record.preferences_json),
            pace=request_record.pace,
            hotel_location_preference=request_record.hotel_location_preference,
            session_id=session_id,
            request_id=_generate_request_id("replan"),
            instruction=instruction,
        )
        return await self.plan_trip(payload)

    async def get_trip(self, plan_id: str) -> TravelPlan:
        plan = await self.repository.get_plan_by_id(plan_id)
        if plan is None:
            raise NotFoundError(code="plan_not_found", message="plan not found", status_code=404)
        return plan

    async def get_trip_plans_by_request(self, request_id: str) -> TripPlanResponse:
        request_record = await self.repository.get_trip_request_by_id(request_id)
        if request_record is None:
            raise NotFoundError(code="request_not_found", message="request not found", status_code=404)

        plans = await self.repository.get_plans_by_request_id(request_id)
        recommended_plan = next((plan for plan in plans if plan.recommend_reason), plans[0] if plans else None)
        return TripPlanResponse(
            status="success",
            request_id=request_id,
            session_id=request_record.session_id,
            recommended_plan_type=recommended_plan.plan_type if recommended_plan else "",
            recommended_reason=recommended_plan.recommend_reason or "" if recommended_plan else "",
            plans=plans[:1],
            warnings=[],
            errors=[],
            module_status={},
        )

    async def list_trip_requests_by_session(self, session_id: str, limit: int = 10) -> TripRequestHistoryResponse:
        rows = await self.repository.list_trip_requests_by_session_id(session_id, limit)
        return TripRequestHistoryResponse(
            status="success",
            session_id=session_id,
            items=[
                TripRequestHistoryItem(
                    request_id=row.id,
                    session_id=row.session_id,
                    origin=row.origin,
                    destination=row.destination,
                    departure_date=row.departure_date,
                    days=row.days,
                    budget=row.budget,
                    pace=row.pace,
                    hotel_location_preference=row.hotel_location_preference,
                    created_at=row.created_at.isoformat() if getattr(row, "created_at", None) else None,
                )
                for row in rows
            ],
        )

    async def export_plan_pdf(self, plan_id: str) -> str:
        from app.services.pdf_service import PDFExportService

        plan = await self.get_trip(plan_id)
        service = PDFExportService()
        return service.export_plan(plan)

    async def _run_domain_agent(
        self,
        *,
        label: str,
        runner: Callable[[], Awaitable[AgentRunResult | None]],
        warnings: list[str],
        module_status: dict[str, Any],
    ) -> AgentRunResult | None:
        try:
            return await runner()
        except asyncio.TimeoutError:
            module_status[label] = {"status": "timeout", "message": f"{label} agent 调用超时"}
            warnings.append(f"{label} agent 调用超时。")
        except Exception as exc:
            logger.warning("%s agent failed: %s", label, exc)
            module_status[label] = {"status": "failed", "message": f"{label} agent 调用失败"}
            warnings.append(f"{label} agent 调用失败。")
        return None

    async def _run_optional_agent(
        self,
        *,
        label: str,
        runner: Callable[[], Awaitable[AgentRunResult | None]],
        warnings: list[str],
        module_status: dict[str, Any],
    ) -> AgentRunResult | None:
        try:
            return await runner()
        except asyncio.TimeoutError:
            module_status[label] = {"status": "timeout", "message": f"{label} agent 调用超时"}
            warnings.append(f"{label} agent 调用超时。")
        except Exception as exc:
            logger.warning("%s agent failed: %s", label, exc)
            module_status[label] = {"status": "failed", "message": f"{label} agent 调用失败"}
            warnings.append(f"{label} agent 调用失败。")
        return None

    async def _persist(self, *, payload: TripRequestInput, response: TripPlanResponse) -> None:
        await self.repository.upsert_chat_session(
            session_id=payload.session_id or "",
            user_id=payload.user_id,
            context_summary=response.recommended_reason,
        )
        await self.repository.save_trip_request(
            request_id=payload.request_id or "",
            payload=payload,
        )
        await self.repository.save_trip_plans(
            request_id=payload.request_id or "",
            plans=response.plans[:1],
            recommended_plan_id=response.plans[0].plan_id if response.plans else None,
        )
        await self.repository.upsert_preference_snapshot(
            snapshot_id=f"pref_{payload.session_id}",
            user_id=payload.user_id,
            session_id=payload.session_id or "",
            themes=payload.preferences,
            budget_range=self.parser.infer_budget_range(payload.budget),
            pace=payload.pace,
            hotel_location=payload.hotel_location_preference,
            notes=response.recommended_reason,
        )
        await self.session.commit()

    @staticmethod
    def _build_transport_query(payload: TripRequestInput) -> str:
        preference_text = "、".join(payload.preferences) if payload.preferences else "未提供偏好"
        pace_text = payload.pace or "未提供节奏偏好"
        return (
            f"用户想在 {payload.departure_date} 从 {payload.origin} 前往 {payload.destination}。"
            f"本次旅行共 {payload.days} 天，整体节奏偏好为 {pace_text}，偏好包括：{preference_text}。"
            "请你只使用铁路相关工具，优先查询高铁或动车。"
            "优先直达；如果没有合适直达，可以继续查询中转。"
            "请根据真实工具结果，筛出少量最有代表性的出行候选，并说明推荐理由。"
        )

    @staticmethod
    def _build_weather_query(payload: TripRequestInput) -> str:
        return (
            f"用户准备去 {payload.destination} 旅行，时间范围是从 {payload.departure_date} 开始连续 {payload.days} 天。"
            "请只查询这几天的真实天气，不要展开无关日期。"
            "如果工具返回多日天气，请尽量覆盖这 3 天以内的全部可用日期。"
            "请整理成适合旅行规划使用的天气摘要、天气结论和注意事项。"
        )

    @staticmethod
    def _build_poi_query(payload: TripRequestInput) -> str:
        preference_text = "、".join(payload.preferences) if payload.preferences else "未提供偏好"
        return (
            f"用户想去 {payload.destination} 旅行 {payload.days} 天，偏好包括：{preference_text}。"
            "请优先使用高德地图的 maps_text_search 查询真实核心景点。"
            "查询词尽量简短，比如“长沙 岳麓书院”“长沙 湖南博物院”“长沙 橘子洲”。"
            "如果需要补充周边点位，再使用 maps_around_search。"
            "不要先反问，直接用工具查询并给结果。"
        )

    @staticmethod
    def _build_hotel_query(payload: TripRequestInput) -> str:
        budget_text = f"总预算参考约 {int(payload.budget)} 元。" if payload.budget else "预算未明确限制。"
        hotel_pref = payload.hotel_location_preference or "未提供酒店位置偏好"
        preference_text = "、".join(payload.preferences) if payload.preferences else "未提供偏好"
        return (
            f"用户要去 {payload.destination} 旅行 {payload.days} 天，预计 {payload.departure_date} 入住。"
            f"{budget_text} 酒店位置偏好：{hotel_pref}。旅行偏好包括：{preference_text}。"
            "预算只作为软约束参考，不要为了压预算编造结果。"
            "请你只使用真实酒店工具，筛出少量适合本次旅行入住的酒店候选，并说明为什么适合。"
        )

    @staticmethod
    def _build_food_query(payload: TripRequestInput) -> str:
        preference_text = "、".join(payload.preferences) if payload.preferences else "未提供偏好"
        return (
            f"用户准备去 {payload.destination} 旅行，偏好包括：{preference_text}。"
            f"请查询 {payload.destination} 的代表性美食。"
            "不要解释，只保留明确的菜名、小吃名、食物名。"
            "不要输出餐厅、商圈、攻略标题。"
            "优先直接返回菜名列表。"
        )

    @staticmethod
    def _agent_payload(run: AgentRunResult | None) -> dict[str, Any] | None:
        if run is None:
            return None
        return {
            "agent_name": run.agent_name,
            "final_text": run.final_text,
            "latest_tool_text": run.latest_tool_message.text if run.latest_tool_message else None,
            "tool_calls": [{"name": item.name, "args": item.args} for item in run.tool_calls],
            "tool_messages": [
                {
                    "tool_name": item.tool_name,
                    "text": item.text,
                }
                for item in run.tool_messages
            ],
        }

    @staticmethod
    def _parse_transport_run(run: AgentRunResult) -> list[TransportOption]:
        for tool_message in reversed(run.tool_messages):
            text = tool_message.text or ""
            if tool_message.tool_name == "get-tickets":
                ticket_rows = parse_ticket_list(text)
                if ticket_rows:
                    return parse_transport_options(ticket_rows)
            if tool_message.tool_name == "get-interline-tickets":
                interline = parse_interline_transport_options(text)
                if interline:
                    return interline
        return []

    @staticmethod
    def _parse_weather_run(run: AgentRunResult, departure_date: str, days: int) -> dict[str, Any]:
        for tool_message in reversed(run.tool_messages):
            text = tool_message.text or ""
            if tool_message.tool_name == "maps_weather":
                try:
                    payload = json.loads(text)
                except Exception:
                    payload = None
                if isinstance(payload, dict):
                    parsed = parse_weather_payload(payload, departure_date, days)
                    if parsed:
                        return parsed
            if tool_message.tool_name in {"get_weather", "maps_weather"} and text:
                parsed = parse_weather_text(text)
                if parsed:
                    return parsed
        return {}

    @staticmethod
    def _parse_poi_run(run: AgentRunResult, destination: str):
        for tool_message in reversed(run.tool_messages):
            text = tool_message.text or ""
            if tool_message.tool_name in {"maps_text_search", "maps_around_search", "maps_search_detail"} and text:
                parsed = parse_poi_text_to_candidates(text, destination)
                if parsed:
                    return parsed
        return []

    @staticmethod
    def _parse_hotel_run(run: AgentRunResult):
        for tool_message in reversed(run.tool_messages):
            text = tool_message.text or ""
            if tool_message.tool_name == "hotel_search_and_recommend" and text:
                parsed = parse_hotel_text_to_candidates(text)
                if parsed:
                    return parsed
        return []

    @staticmethod
    def _parse_food_run(run: AgentRunResult):
        if run.final_text:
            parsed = parse_food_text_to_candidates(run.final_text)
            if parsed:
                return parsed
        for tool_message in reversed(run.tool_messages):
            text = tool_message.text or ""
            if text:
                parsed = parse_food_text_to_candidates(text)
                if parsed:
                    return parsed
        return []

    @staticmethod
    def _parse_preferences_json(raw: str | None) -> list[str]:
        if not raw:
            return []
        try:
            value = json.loads(raw)
        except Exception:
            return []
        return value if isinstance(value, list) else []
