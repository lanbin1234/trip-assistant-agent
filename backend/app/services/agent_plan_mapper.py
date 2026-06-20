from __future__ import annotations

import re
import uuid

from app.agents.schemas import (
    PlannerDailyPlan,
    PlannerFoodItem,
    PlannerHotelItem,
    PlannerPoiItem,
    PlannerTravelPlan,
    StructuredPlannerResult,
)
from app.models.travel import (
    DailyPlan,
    FoodInfo,
    HotelInfo,
    PoiInfo,
    PriceInfo,
    VisitOrderItem,
    RouteStep,
    TransportOption,
    TravelPlan,
)


def _generate_plan_id() -> str:
    return f"plan_{uuid.uuid4().hex[:12]}"


class AgentPlanMapper:
    @classmethod
    def to_travel_plan(
        cls,
        *,
        payload,
        planner_result: StructuredPlannerResult,
        transport_options: list[TransportOption],
        poi_candidates: list[PoiInfo] | None = None,
        hotel_candidates: list[HotelInfo] | None = None,
        food_candidates: list[FoodInfo] | None = None,
        weather_info: dict | None = None,
    ) -> TravelPlan | None:
        item = planner_result.plan
        if item is None:
            return None
        return cls._to_travel_plan(
            payload=payload,
            plan=item,
            selected_transport=cls._pick_transport_option(
                transport_options=transport_options,
                plan=item,
            ),
            poi_candidates=poi_candidates or [],
            hotel_candidates=hotel_candidates or [],
            food_candidates=food_candidates or [],
            weather_info=weather_info or {},
        )

    @staticmethod
    def sanitize_when_no_poi(
        plan: TravelPlan,
        *,
        has_transport: bool,
        has_hotel: bool,
        has_food: bool,
    ) -> TravelPlan:
        summary_parts: list[str] = []
        if has_transport and plan.transport_option:
            train_label = plan.transport_option.train_code or "已查到的去程交通"
            summary_parts.append(f"本次方案使用真实交通结果，去程参考 {train_label}。")
        else:
            summary_parts.append("本次方案未查到可确认的景点结果，先以交通、住宿和弹性时间安排为主。")

        if has_hotel and plan.hotel_options:
            summary_parts.append("住宿部分使用已查到的真实酒店候选。")
        if has_food and plan.food_options:
            summary_parts.append("饮食部分仅保留已查到的真实本地美食。")
        summary_parts.append("由于景点模块本次没有返回可确认候选，页面不再展示任何具体景点推荐。")

        sanitized_days: list[DailyPlan] = []
        for day in plan.daily_plans:
            if day.day_index == 1 and has_transport:
                theme = "抵达当日｜交通接驳与弹性时间"
                day_summary = "首日以真实交通到达、酒店入住和弹性时间安排为主；当前未查到可确认景点，因此不展示具体景点行程。"
                morning_plan = day.morning_plan[:1] or ["按真实交通结果完成出发与抵达"]
            else:
                theme = f"第 {day.day_index} 天｜自由活动与弹性时间"
                day_summary = "当前未查到可确认景点，建议以酒店周边活动、本地用餐和灵活安排为主。"
                morning_plan = ["当前未查到可确认景点，上午以自由活动或休整为主"]

            afternoon_plan = ["当前未查到可确认景点，下午不展示具体景点安排"]
            evening_plan = (
                [f"晚上可优先安排真实查到的本地美食：{', '.join(food.name for food in plan.food_options[:3])}"]
                if has_food and plan.food_options
                else ["晚上以自由活动或酒店周边休整为主"]
            )

            sanitized_days.append(
                day.model_copy(
                    update={
                        "theme": theme,
                        "day_summary": day_summary,
                        "pois": [],
                        "visit_order": [],
                        "route_steps": [],
                        "morning_plan": morning_plan,
                        "afternoon_plan": afternoon_plan,
                        "evening_plan": evening_plan,
                    }
                )
            )

        return plan.model_copy(
            update={
                "summary": " ".join(summary_parts),
                "highlights": [],
                "recommend_reason": "当前方案仅基于已查到的真实交通、酒店、天气和美食结果生成；由于景点模块没有返回可确认候选，本次不展示具体景点推荐。",
                "daily_plans": sanitized_days,
            }
        )

    @staticmethod
    def _pick_transport_option(
        *,
        transport_options: list[TransportOption],
        plan: PlannerTravelPlan,
    ) -> TransportOption | None:
        if not transport_options:
            return None
        if plan.transport_train_code:
            for option in transport_options:
                if option.train_code == plan.transport_train_code:
                    return option
        if plan.transport_departure_time and plan.transport_arrival_time:
            for option in transport_options:
                if (
                    option.departure_time == plan.transport_departure_time
                    and option.arrival_time == plan.transport_arrival_time
                ):
                    return option
        return transport_options[0]

    @classmethod
    def _to_travel_plan(
        cls,
        *,
        payload,
        plan: PlannerTravelPlan,
        selected_transport: TransportOption | None,
        poi_candidates: list[PoiInfo],
        hotel_candidates: list[HotelInfo],
        food_candidates: list[FoodInfo],
        weather_info: dict,
    ) -> TravelPlan:
        hotels = [hotel for item in plan.hotels if (hotel := cls._to_hotel(item, hotel_candidates)) is not None]
        foods = [food for item in plan.foods if (food := cls._to_food(item, food_candidates)) is not None]
        daily_plans = [cls._to_daily_plan(item, poi_candidates) for item in plan.daily_plans]

        transport = selected_transport
        if transport is not None and plan.transport_train_code:
            transport = TransportOption(
                transport_type=transport.transport_type,
                from_name=transport.from_name,
                to_name=transport.to_name,
                departure_time=plan.transport_departure_time or transport.departure_time,
                arrival_time=plan.transport_arrival_time or transport.arrival_time,
                duration_minutes=plan.transport_duration_minutes or transport.duration_minutes,
                price=transport.price,
                transfer_count=transport.transfer_count,
                train_code=plan.transport_train_code or transport.train_code,
                summary=plan.transport_summary or transport.summary,
            )

        return TravelPlan(
            plan_id=_generate_plan_id(),
            plan_type=plan.plan_type,
            summary=plan.summary,
            highlights=plan.highlights,
            origin=payload.origin,
            destination=payload.destination,
            departure_date=payload.departure_date,
            days=payload.days,
            budget=payload.budget,
            preferences=payload.preferences,
            pace=payload.pace,
            hotel_preference=payload.hotel_location_preference,
            transport_option=transport,
            hotel_options=hotels,
            food_options=foods,
            daily_plans=daily_plans,
            weather_info=plan.weather_info or weather_info.get("summary"),
            total_estimated_cost=plan.total_estimated_cost,
            recommend_reason=plan.recommend_reason,
        )

    @classmethod
    def _to_daily_plan(
        cls,
        item: PlannerDailyPlan,
        poi_candidates: list[PoiInfo],
    ) -> DailyPlan:
        pois = cls._collect_daily_pois(item, poi_candidates)
        route_steps = [RouteStep(**step.model_dump()) for step in item.route_steps]
        visit_order = [
            VisitOrderItem(
                order=index,
                poi=poi,
                stay_duration_minutes=int((poi.visit_duration_hours or 0) * 60) if poi.visit_duration_hours else None,
            )
            for index, poi in enumerate(pois, start=1)
        ]
        return DailyPlan(
            day_index=item.day_index,
            date=item.date,
            theme=item.theme,
            day_summary=item.day_summary,
            area_hint=item.area_hint,
            hotel=None,
            pois=pois,
            visit_order=visit_order,
            route_steps=route_steps,
            food_recommendations=[],
            morning_plan=item.morning_plan,
            afternoon_plan=item.afternoon_plan,
            evening_plan=item.evening_plan,
            meal_plan=item.meal_plan,
            transport_advice=item.transport_advice,
            weather_summary=item.weather_summary,
            tips=item.tips,
            estimated_cost=None,
        )

    @classmethod
    def _collect_daily_pois(
        cls,
        item: PlannerDailyPlan,
        poi_candidates: list[PoiInfo],
    ) -> list[PoiInfo]:
        pois: list[PoiInfo] = []
        seen: set[str] = set()

        for item_poi in item.pois:
            poi = cls._to_poi(item_poi, poi_candidates)
            if poi is None:
                continue
            key = _normalize_place_name(poi.name)
            if key and key not in seen:
                seen.add(key)
                pois.append(poi)

        text_sources = "\n".join(
            filter(
                None,
                [
                    item.theme or "",
                    item.day_summary or "",
                    *item.morning_plan,
                    *item.afternoon_plan,
                    *item.evening_plan,
                ],
            )
        )
        for poi in _extract_pois_from_text(text_sources, poi_candidates):
            key = _normalize_place_name(poi.name)
            if key and key not in seen:
                seen.add(key)
                pois.append(poi)

        return pois

    @staticmethod
    def _to_poi(item: PlannerPoiItem, poi_candidates: list[PoiInfo]) -> PoiInfo | None:
        for candidate in poi_candidates:
            if _same_place_name(candidate.name, item.name):
                return candidate.model_copy(
                    update={
                        "description": item.description or candidate.description,
                        "category": item.category or candidate.category,
                        "visit_duration_hours": item.suggested_duration_hours or candidate.visit_duration_hours,
                    }
                )
        return None

    @staticmethod
    def _to_hotel(item: PlannerHotelItem, hotel_candidates: list[HotelInfo]) -> HotelInfo | None:
        for candidate in hotel_candidates:
            if _same_place_name(candidate.name, item.name):
                return candidate.model_copy(
                    update={
                        "address": item.address or candidate.address,
                        "description": item.reason or candidate.description,
                        "star_rating": item.star_rating or candidate.star_rating,
                    }
                )
        return None

    @staticmethod
    def _to_food(item: PlannerFoodItem, food_candidates: list[FoodInfo]) -> FoodInfo | None:
        for candidate in food_candidates:
            if _same_place_name(candidate.name, item.name):
                return candidate.model_copy(
                    update={
                        "description": item.description or candidate.description,
                    }
                )
        return None


def _normalize_place_name(value: str | None) -> str:
    if not value:
        return ""
    normalized = value.strip().lower()
    normalized = re.sub(r"[（(].*?[）)]", "", normalized)
    normalized = re.sub(r"[\s\-—_·,，。、“”\"'`]+", "", normalized)
    replacements = {
        "博物院": "博物",
        "博物馆": "博物",
        "风景区": "",
        "景区": "",
        "旅游区": "",
        "长沙市": "长沙",
        "湖南省": "湖南",
    }
    for old, new in replacements.items():
        normalized = normalized.replace(old, new)
    return normalized


def _same_place_name(left: str | None, right: str | None) -> bool:
    left_signatures = _place_signatures(left)
    right_signatures = _place_signatures(right)
    if not left_signatures or not right_signatures:
        return False
    return any(
        left_sig == right_sig or left_sig in right_sig or right_sig in left_sig
        for left_sig in left_signatures
        for right_sig in right_signatures
    )


def _place_signatures(value: str | None) -> set[str]:
    normalized = _normalize_place_name(value)
    if not normalized:
        return set()
    signatures = {normalized}
    compact = normalized.replace("省", "").replace("市", "")
    if compact:
        signatures.add(compact)
    return {item for item in signatures if item}


def _extract_pois_from_text(text: str, poi_candidates: list[PoiInfo]) -> list[PoiInfo]:
    normalized_text = _normalize_place_name(text)
    if not normalized_text:
        return []

    matched: list[tuple[int, PoiInfo]] = []
    for candidate in poi_candidates:
        positions = [
            normalized_text.find(signature)
            for signature in _place_signatures(candidate.name)
            if signature and normalized_text.find(signature) >= 0
        ]
        if positions:
            matched.append((min(positions), candidate))

    matched.sort(key=lambda item: item[0])
    return [candidate for _, candidate in matched]
