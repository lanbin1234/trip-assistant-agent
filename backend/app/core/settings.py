from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "backend" / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Trip Assistant Backend"
    app_env: Literal["dev", "test", "prod"] = "dev"
    app_debug: bool = True
    api_prefix: str = "/api/v1"

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_base_url: str | None = Field(default=None, alias="OPENAI_BASE_URL")
    agent_model: str = Field(default="gpt-4.1-mini", alias="AGENT_MODEL")
    tavily_api_key: str | None = Field(default=None, alias="TAVILY_API_KEY")
    my12306_mcp_url: str | None = Field(default=None, alias="MY12306_MCP_URL")
    amap_mcp_url: str | None = Field(default=None, alias="AMAP_MCP_URL")
    hotel_mcp_url: str | None = Field(default=None, alias="HOTEL_MCP_URL")

    redis_url: str = Field(default="redis://127.0.0.1:6379/0", alias="REDIS_URL")
    sqlite_url: str = Field(
        default=f"sqlite+aiosqlite:///{(DATA_DIR / 'trip_assistant.db').as_posix()}",
        alias="SQLITE_URL",
    )

    mcp_max_tool_round: int = 3
    mcp_max_tool_calls: int = 20
    mcp_tool_timeout_seconds: int = 45
    mcp_tool_retry_count: int = 1
    food_search_timeout_seconds: int = 30
    agent_request_timeout_seconds: int = 300

    pdf_output_dir: str = str(DATA_DIR / "exports")
    docs_dir: str = str(PROJECT_ROOT / "docs")


settings = Settings()
