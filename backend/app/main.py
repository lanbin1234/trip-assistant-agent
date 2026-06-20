from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.exceptions import AppError
from app.core.logging import configure_logging, get_logger
from app.core.settings import settings
from app.storage.database import Base, engine
from app.storage import tables as _tables  # noqa: F401


configure_logging()
logger = get_logger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        debug=settings.app_debug,
    )

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "data": None,
                "error": exc.to_dict(),
            },
        )

    @app.get("/", tags=["root"])
    async def root() -> dict[str, str]:
        return {"message": "Trip Assistant Backend is running."}

    app.include_router(api_router, prefix=settings.api_prefix)

    @app.on_event("startup")
    async def on_startup() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    return app


app = create_app()
