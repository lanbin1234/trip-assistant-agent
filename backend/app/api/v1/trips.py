from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.travel import TripPlanResponse, TripRequestInput
from app.schemas.trip import TripExportResponse, TripPlanDetailResponse, TripPlanRequest, TripReplanRequest, TripRequestHistoryResponse
from app.services.agent_service import AgentService
from app.services.parser_service import RequestParserService
from app.services.trip_service import TripPlanningService
from app.storage.database import get_db_session
from app.mcp.client import MCPToolRegistry


router = APIRouter(prefix="/trips", tags=["trips"])


def get_trip_service(session: AsyncSession = Depends(get_db_session)) -> TripPlanningService:
    registry = MCPToolRegistry()
    return TripPlanningService(
        session=session,
        agent_service=AgentService(registry),
        parser=RequestParserService(),
    )


@router.post("/plan", response_model=TripPlanDetailResponse)
async def create_plan(payload: TripPlanRequest, service: TripPlanningService = Depends(get_trip_service)) -> TripPlanDetailResponse:
    response: TripPlanResponse = await service.plan_trip(
        payload=TripRequestInput(
            origin=payload.origin,
            destination=payload.destination,
            departure_date=payload.departure_date,
            days=payload.days,
            budget=payload.budget,
            preferences=payload.preferences,
            pace=payload.pace,
            hotel_location_preference=payload.hotel_location_preference,
            user_id=payload.user_id,
            session_id=payload.session_id,
        )
    )
    return TripPlanDetailResponse(
        status=response.status,
        request_id=response.request_id,
        session_id=response.session_id,
        recommended_plan_type=response.recommended_plan_type,
        recommended_reason=response.recommended_reason,
        plans=response.plans,
        warnings=response.warnings,
        errors=response.errors,
        module_status=response.module_status,
    )


@router.post("/replan", response_model=TripPlanDetailResponse)
async def replan(payload: TripReplanRequest, service: TripPlanningService = Depends(get_trip_service)) -> TripPlanDetailResponse:
    response = await service.replan_trip(
        session_id=payload.session_id,
        request_id=payload.request_id,
        instruction=payload.instruction,
    )
    return TripPlanDetailResponse(
        status=response.status,
        request_id=response.request_id,
        session_id=response.session_id,
        recommended_plan_type=response.recommended_plan_type,
        recommended_reason=response.recommended_reason,
        plans=response.plans,
        warnings=response.warnings,
        errors=response.errors,
        module_status=response.module_status,
    )


@router.get("/{plan_id}", response_model=TripPlanDetailResponse)
async def get_plan(plan_id: str, service: TripPlanningService = Depends(get_trip_service)) -> TripPlanDetailResponse:
    plan = await service.get_trip(plan_id)
    return TripPlanDetailResponse(
        status="success",
        request_id=plan.plan_id,
        session_id=None,
        recommended_plan_type=plan.plan_type,
        recommended_reason=plan.recommend_reason or "",
        plans=[plan],
        module_status={},
    )


@router.get("/requests/{request_id}", response_model=TripPlanDetailResponse)
async def get_plans_by_request(request_id: str, service: TripPlanningService = Depends(get_trip_service)) -> TripPlanDetailResponse:
    response = await service.get_trip_plans_by_request(request_id)
    return TripPlanDetailResponse(
        status=response.status,
        request_id=response.request_id,
        session_id=response.session_id,
        recommended_plan_type=response.recommended_plan_type,
        recommended_reason=response.recommended_reason,
        plans=response.plans,
        warnings=response.warnings,
        errors=response.errors,
        module_status=response.module_status,
    )


@router.get("/sessions/{session_id}/requests", response_model=TripRequestHistoryResponse)
async def get_requests_by_session(
    session_id: str,
    limit: int = 10,
    service: TripPlanningService = Depends(get_trip_service),
) -> TripRequestHistoryResponse:
    return await service.list_trip_requests_by_session(session_id, limit)


@router.post("/{plan_id}/export-pdf", response_model=TripExportResponse)
async def export_plan(plan_id: str, service: TripPlanningService = Depends(get_trip_service)) -> TripExportResponse:
    file_path = await service.export_plan_pdf(plan_id)
    return TripExportResponse(
        request_id=plan_id,
        plan_id=plan_id,
        file_path=file_path,
    )


@router.get("/{plan_id}/export-pdf/download")
async def download_plan_pdf(plan_id: str, service: TripPlanningService = Depends(get_trip_service)) -> FileResponse:
    file_path = await service.export_plan_pdf(plan_id)
    path = Path(file_path)
    return FileResponse(
        path=path,
        filename=path.name,
        media_type="application/pdf",
    )
