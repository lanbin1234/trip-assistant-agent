from __future__ import annotations

from app.core.settings import settings


MY12306_MCP_SERVER_CONFIG = {
    "url": settings.my12306_mcp_url or "",
    "transport": "sse",
}

AMAP_MCP_SERVER_CONFIG = {
    "url": settings.amap_mcp_url or "",
    "transport": "sse",
}

HOTEL_MCP_SERVER_CONFIG = {
    "url": settings.hotel_mcp_url or "",
    "transport": "sse",
}


MCP_SERVER_CONFIGS: dict[str, dict[str, str]] = {
    "my12306_mcp": MY12306_MCP_SERVER_CONFIG,
    "amap_mcp": AMAP_MCP_SERVER_CONFIG,
    "hotel_mcp": HOTEL_MCP_SERVER_CONFIG,
}
