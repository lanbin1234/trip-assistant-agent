from __future__ import annotations


# Fill in your own MCP service endpoints here.
# Example transport is SSE, because the current project uses
# langchain_mcp_adapters.MultiServerMCPClient with remote SSE servers.

MY12306_MCP_SERVER_CONFIG = {
    "url": "",
    "transport": "sse",
}

AMAP_MCP_SERVER_CONFIG = {
    "url": "",
    "transport": "sse",
}

HOTEL_MCP_SERVER_CONFIG = {
    "url": "",
    "transport": "sse",
}


MCP_SERVER_CONFIGS: dict[str, dict[str, str]] = {
    "my12306_mcp": MY12306_MCP_SERVER_CONFIG,
    "amap_mcp": AMAP_MCP_SERVER_CONFIG,
    "hotel_mcp": HOTEL_MCP_SERVER_CONFIG,
}
