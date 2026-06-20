from __future__ import annotations

import asyncio
import json
from typing import Any

from langchain.agents import create_agent
from langchain_tavily import TavilySearch

from app.agents.factory import build_agent
from app.agents.schemas import ParsedTravelRequest, PlannerOutput, StructuredPlannerResult
from app.agents.tool_agent_models import AgentRunResult
from app.core.logging import get_logger
from app.core.settings import settings
from app.mcp.client import MCPToolRegistry
from app.prompts.agent_prompts import AGENT_PROMPTS
from app.services.tool_calling_agent_service import ToolCallingAgentService


logger = get_logger(__name__)


class AgentService:
    def __init__(self, registry: MCPToolRegistry | None = None) -> None:
        self.registry = registry or MCPToolRegistry()
        self.tool_runner = ToolCallingAgentService(self.registry)

    def get_prompt(self, key: str) -> str:
        return AGENT_PROMPTS[key]

    async def parse_request(self, user_text: str) -> ParsedTravelRequest | None:
        try:
            agent = build_agent(
                system_prompt=self.get_prompt("request_parse"),
                tools=[],
                response_format=ParsedTravelRequest,
                name="request_parser_agent",
            )
            result = await agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_text,
                        }
                    ]
                }
            )
            structured = result.get("structured_response")
            if isinstance(structured, ParsedTravelRequest):
                return structured
        except Exception as exc:
            logger.warning("Structured request parse failed: %s", exc)
        return None

    async def run_transport_agent(self, user_message: str) -> AgentRunResult:
        return await self.tool_runner.run_agent(
            agent_name="transport_agent",
            prompt_key="transport",
            category="transport",
            user_message=user_message,
        )

    async def run_weather_agent(self, user_message: str) -> AgentRunResult:
        return await self.tool_runner.run_agent(
            agent_name="weather_agent",
            prompt_key="weather",
            category="weather",
            user_message=user_message,
        )

    async def run_poi_agent(self, user_message: str) -> AgentRunResult:
        return await self.tool_runner.run_agent(
            agent_name="poi_agent",
            prompt_key="poi",
            category="poi",
            user_message=user_message,
        )

    async def run_hotel_agent(self, user_message: str) -> AgentRunResult:
        return await self.tool_runner.run_agent(
            agent_name="hotel_agent",
            prompt_key="hotel",
            category="hotel",
            user_message=user_message,
        )

    async def run_food_agent(self, user_message: str) -> AgentRunResult | None:
        if not settings.tavily_api_key:
            return None
        try:
            tool = TavilySearch(
                max_results=2,
                include_answer=True,
                search_depth="advanced",
                topic="general",
                country="china",
                tavily_api_key=settings.tavily_api_key,
            )
        except Exception as exc:
            logger.warning("Init TavilySearch failed: %s", exc)
            return None

        try:
            return await self.tool_runner.run_food_agent(
                agent_name="food_agent",
                tool=tool,
                user_message=user_message,
            )
        except Exception as exc:
            logger.warning("Food agent failed: %s", exc)
            return None

    async def build_planner_summary(self, payload: dict[str, Any]) -> PlannerOutput | None:
        try:
            agent = build_agent(
                system_prompt=self.get_prompt("planner"),
                tools=[],
                response_format=PlannerOutput,
                name="planner_agent",
            )
            result = await asyncio.wait_for(
                agent.ainvoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": json.dumps(payload, ensure_ascii=False),
                            }
                        ]
                    }
                ),
                timeout=settings.agent_request_timeout_seconds,
            )
            structured = result.get("structured_response")
            if isinstance(structured, PlannerOutput):
                return structured
        except Exception as exc:
            logger.warning("Planner agent summary failed: %s", exc)
        return None

    async def build_structured_plan(self, payload: dict[str, Any]) -> StructuredPlannerResult | None:
        try:
            agent = build_agent(
                system_prompt=self.get_prompt("planner"),
                tools=[],
                response_format=StructuredPlannerResult,
                name="planner_agent",
            )
            result = await asyncio.wait_for(
                agent.ainvoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": json.dumps(payload, ensure_ascii=False),
                            }
                        ]
                    }
                ),
                timeout=settings.agent_request_timeout_seconds,
            )
            structured = result.get("structured_response")
            if isinstance(structured, StructuredPlannerResult):
                return structured
        except Exception as exc:
            logger.warning("Structured planner failed: %s", exc)
        return None
