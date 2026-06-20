from __future__ import annotations

from pydantic import BaseModel, Field

from app.models.travel import TravelPlan


class TripPlanRequest(BaseModel):
    origin: str
    destination: str
    departure_date: str
    days: int = Field(ge=1, le=30)
    budget: float | None = None
    preferences: list[str] = Field(default_factory=list)
    pace: str | None = None
    hotel_location_preference: str | None = None
    user_id: str | None = None
    session_id: str | None = None


class TripReplanRequest(BaseModel):
    session_id: str
    request_id: str
    instruction: str


class TripPlanDetailResponse(BaseModel):
    status: str = "success"
    request_id: str
    session_id: str | None = None
    recommended_plan_type: str
    recommended_reason: str
    plans: list[TravelPlan] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    module_status: dict[str, object] = Field(default_factory=dict)


class TripRequestHistoryItem(BaseModel):
    request_id: str
    session_id: str
    origin: str
    destination: str
    departure_date: str
    days: int
    budget: float | None = None
    pace: str | None = None
    hotel_location_preference: str | None = None
    created_at: str | None = None


class TripRequestHistoryResponse(BaseModel):
    status: str = "success"
    session_id: str
    items: list[TripRequestHistoryItem] = Field(default_factory=list)


class TripExportResponse(BaseModel):
    status: str = "success"
    request_id: str
    plan_id: str
    file_path: str
