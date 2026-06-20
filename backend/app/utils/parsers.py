from __future__ import annotations

import json
import re
from typing import Any


MCP_ERROR_PATTERNS = (
    "MCP error",
    "Input validation error",
    "Station not found",
    "Cannot read properties of undefined",
    "没有查询到相关车次信息",
)


def safe_json_loads(text: str) -> Any | None:
    try:
        return json.loads(text)
    except Exception:
        return None


def classify_mcp_text(text: str) -> str:
    if not text or not text.strip():
        return "empty"
    if any(pattern in text for pattern in MCP_ERROR_PATTERNS):
        return "error"
    return "ok"


def extract_first_json_block(text: str) -> Any | None:
    match = re.search(r"(\{.*\}|\[.*\])", text, re.S)
    if not match:
        return None
    return safe_json_loads(match.group(1))

