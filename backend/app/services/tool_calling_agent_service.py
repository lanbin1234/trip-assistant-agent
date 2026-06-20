from __future__ import annotations

import asyncio
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage

from app.agents.factory import build_agent
from app.agents.tool_agent_models import AgentRunResult, ToolCallRecord, ToolMessageRecord
from app.core.logging import get_logger
from app.core.settings import settings
from app.mcp.client import MCPToolRegistry
from app.prompts.agent_prompts import AGENT_PROMPTS


logger = get_logger(__name__)


class ToolCallingAgentService:
    def __init__(self, registry: MCPToolRegistry) -> None:
        self.registry = registry

    async def run_agent(
        self,
        *,
        agent_name: str,
        prompt_key: str,
        category: str,
        user_message: str,
    ) -> AgentRunResult:
        tools = await self.registry.get_tools(category)
        agent = build_agent(
            system_prompt=AGENT_PROMPTS[prompt_key],
            tools=tools,
            name=agent_name,
        )
        result = await self._invoke_with_retry(
            lambda: asyncio.wait_for(
                agent.ainvoke({"messages": [("user", user_message)]}),
                timeout=settings.agent_request_timeout_seconds,
            ),
            agent_name=agent_name,
        )
        return self._parse_agent_result(agent_name=agent_name, raw_result=result)

    async def run_food_agent(
        self,
        *,
        agent_name: str,
        tool,
        user_message: str,
    ) -> AgentRunResult:
        agent = build_agent(
            system_prompt=AGENT_PROMPTS["food"],
            tools=[tool],
            name=agent_name,
        )
        result = await self._invoke_with_retry(
            lambda: asyncio.wait_for(
                agent.ainvoke({"messages": [("user", user_message)]}),
                timeout=settings.food_search_timeout_seconds,
            ),
            agent_name=agent_name,
        )
        return self._parse_agent_result(agent_name=agent_name, raw_result=result)

    async def _invoke_with_retry(self, invoke, *, agent_name: str) -> dict[str, Any]:
        last_error: Exception | None = None
        total_attempts = 1 + max(settings.mcp_tool_retry_count, 0)

        for attempt in range(1, total_attempts + 1):
            try:
                return await invoke()
            except Exception as exc:
                last_error = exc
                if attempt >= total_attempts:
                    break
                logger.warning("%s attempt %s/%s failed, retrying: %s", agent_name, attempt, total_attempts, exc)
                await asyncio.sleep(1)

        assert last_error is not None
        raise last_error

    def _parse_agent_result(self, *, agent_name: str, raw_result: dict[str, Any]) -> AgentRunResult:
        messages = raw_result.get("messages") or []
        final_text = ""
        tool_calls: list[ToolCallRecord] = []
        tool_messages: list[ToolMessageRecord] = []
        ai_messages: list[str] = []

        for message in messages:
            parsed = self._coerce_message(message)
            if parsed is None:
                continue

            if isinstance(parsed, AIMessage):
                content = self._message_text(parsed.content)
                if content:
                    ai_messages.append(content)
                    final_text = content
                for call in parsed.tool_calls or []:
                    tool_calls.append(
                        ToolCallRecord(
                            id=call.get("id"),
                            name=call.get("name", ""),
                            args=call.get("args") or {},
                        )
                    )
            elif isinstance(parsed, ToolMessage):
                text = self._message_text(parsed.content)
                tool_messages.append(
                    ToolMessageRecord(
                        tool_name=parsed.name or "",
                        tool_call_id=getattr(parsed, "tool_call_id", None),
                        text=text,
                        raw_content=parsed.content,
                    )
                )
            elif isinstance(parsed, HumanMessage):
                continue

        return AgentRunResult(
            agent_name=agent_name,
            final_text=final_text,
            raw_result=raw_result,
            tool_calls=tool_calls,
            tool_messages=tool_messages,
            ai_messages=ai_messages,
        )

    @staticmethod
    def _coerce_message(message: Any) -> BaseMessage | None:
        if isinstance(message, BaseMessage):
            return message
        return None

    @staticmethod
    def _message_text(content: Any) -> str:
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, dict):
                    text = item.get("text")
                    if isinstance(text, str) and text.strip():
                        parts.append(text.strip())
                elif isinstance(item, str) and item.strip():
                    parts.append(item.strip())
            return "\n".join(parts).strip()
        if content is None:
            return ""
        return str(content).strip()
