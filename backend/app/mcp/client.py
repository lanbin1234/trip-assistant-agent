from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from app.core.exceptions import MCPToolError
from app.mcp.config import MCP_SERVER_CONFIGS
from app.utils.parsers import classify_mcp_text


TRANSPORT_TOOL_NAMES = {
    "get-current-date",
    "get-station-code-of-citys",
    "get-station-code-by-names",
    "get-tickets",
    "get-interline-tickets",
    "get-train-route-stations",
}

POI_TOOL_NAMES = {
    "maps_text_search",
    "maps_around_search",
    "maps_search_detail",
    "maps_geo",
}

HOTEL_TOOL_NAMES = {
    "hotel_search_and_recommend",
}

WEATHER_TOOL_NAMES = {
    "maps_weather",
}

MAP_TOOL_NAMES = {
    "maps_geo",
    "maps_distance",
    "maps_direction_transit_integrated",
    "maps_search_detail",
    "maps_direction_walking",
    "maps_direction_driving",
    "maps_regeocode",
}


@dataclass
class MCPCallResult:
    status: str
    tool_name: str
    content: str
    raw: Any | None = None


class MCPToolRegistry:
    def __init__(self) -> None:
        self._client = MultiServerMCPClient(MCP_SERVER_CONFIGS)
        self._tool_cache: dict[str, list[BaseTool]] = {}
        self._all_tools: list[BaseTool] | None = None
        self._load_lock = asyncio.Lock()

    async def get_tools(self, category: str) -> list[BaseTool]:
        if category in self._tool_cache:
            return self._tool_cache[category]

        tools = await self._get_all_tools()
        allowed = self._filter_tools(category, tools)
        self._tool_cache[category] = allowed
        return allowed

    async def _get_all_tools(self) -> list[BaseTool]:
        if self._all_tools is not None:
            return self._all_tools

        async with self._load_lock:
            if self._all_tools is None:
                self._all_tools = await self._client.get_tools()
        return self._all_tools

    def _filter_tools(self, category: str, tools: list[BaseTool]) -> list[BaseTool]:
        tool_map = {
            "transport": TRANSPORT_TOOL_NAMES,
            "poi": POI_TOOL_NAMES,
            "hotel": HOTEL_TOOL_NAMES,
            "weather": WEATHER_TOOL_NAMES,
            "route": MAP_TOOL_NAMES,
            "planner": set(),
        }
        allowed_names = tool_map.get(category, set())
        if not allowed_names:
            return []
        return [tool for tool in tools if tool.name in allowed_names]

    async def call_tool(self, tool: BaseTool, args: dict[str, Any]) -> MCPCallResult:
        try:
            raw = await tool.ainvoke(args)
        except Exception as exc:
            raise MCPToolError(
                code="mcp_tool_failed",
                message=f"Tool {tool.name} invocation failed",
                detail=str(exc),
            ) from exc

        content = self._normalize_tool_output(raw)
        status = classify_mcp_text(content)
        return MCPCallResult(status=status, tool_name=tool.name, content=content, raw=raw)

    @staticmethod
    def _normalize_tool_output(raw: Any) -> str:
        if isinstance(raw, str):
            return raw
        if isinstance(raw, list):
            parts: list[str] = []
            for item in raw:
                if isinstance(item, dict):
                    text = item.get("text")
                    if text:
                        parts.append(text)
                else:
                    parts.append(str(item))
            return "\n".join(parts).strip()
        if isinstance(raw, dict):
            return str(raw.get("text", raw))
        return str(raw)
