from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCallRecord:
    id: str | None
    name: str
    args: dict[str, Any]


@dataclass
class ToolMessageRecord:
    tool_name: str
    tool_call_id: str | None
    text: str
    raw_content: Any = None


@dataclass
class AgentRunResult:
    agent_name: str
    final_text: str
    raw_result: dict[str, Any]
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    tool_messages: list[ToolMessageRecord] = field(default_factory=list)
    ai_messages: list[str] = field(default_factory=list)

    def latest_tool_text(self, tool_name: str) -> str | None:
        for item in reversed(self.tool_messages):
            if item.tool_name == tool_name:
                return item.text
        return None

    @property
    def latest_tool_message(self) -> ToolMessageRecord | None:
        return self.tool_messages[-1] if self.tool_messages else None
