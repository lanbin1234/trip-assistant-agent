from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "trip-assistant-backend"


class ErrorResponse(BaseModel):
    code: str
    message: str
    detail: Any | None = None


class APIResponse(BaseModel):
    status: str = Field(default="success")
    data: Any | None = None
    error: ErrorResponse | None = None

