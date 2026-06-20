from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int = 400
    detail: Any | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "detail": self.detail,
        }


class MCPToolError(AppError):
    pass


class ValidationAppError(AppError):
    pass


class NotFoundError(AppError):
    pass

