from __future__ import annotations

import json
from typing import Any

from pydantic import AliasChoices, BaseModel, Field, model_validator


class ParsedTravelRequest(BaseModel):
    origin: str | None = None
    destination: str | None = None
    departure_date: str | None = None
    days: int | None = None
    budget: float | None = None
    preferences: list[str] = Field(default_factory=list)
    pace: str | None = None
    hotel_location_preference: str | None = None
    instruction: str | None = None


class WeatherSummaryOutput(BaseModel):
    summary: str
    tips: list[str] = Field(default_factory=list)


class PlanCandidateOutput(BaseModel):
    plan_type: str
    summary: str
    recommend_reason: str


class PlannerOutput(BaseModel):
    recommended_plan_type: str
    recommended_reason: str
    plan_candidate: PlanCandidateOutput | None = None


class PlannerPoiItem(BaseModel):
    name: str
    category: str | None = None
    description: str | None = None
    suggested_duration_hours: float | None = None


class PlannerHotelItem(BaseModel):
    name: str
    price_text: str | None = None
    star_rating: str | None = None
    address: str | None = None
    reason: str | None = None


class PlannerFoodItem(BaseModel):
    name: str
    description: str | None = None


class PlannerRouteStep(BaseModel):
    from_place: str
    to_place: str
    transport_mode: str | None = None
    duration_minutes: int | None = None
    distance_meters: int | None = None
    instruction: str | None = None


class PlannerDailyPlan(BaseModel):
    day_index: int = Field(validation_alias=AliasChoices("day_index", "day"))
    date: str
    theme: str | None = None
    day_summary: str | None = None
    area_hint: str | None = None
    weather_summary: str | None = None
    morning_plan: list[str] = Field(default_factory=list)
    afternoon_plan: list[str] = Field(default_factory=list)
    evening_plan: list[str] = Field(default_factory=list)
    meal_plan: list[str] = Field(default_factory=list)
    transport_advice: str | None = None
    tips: list[str] = Field(default_factory=list)
    pois: list[PlannerPoiItem] = Field(default_factory=list)
    route_steps: list[PlannerRouteStep] = Field(default_factory=list)


class PlannerTravelPlan(BaseModel):
    plan_type: str = "推荐方案"
    summary: str | None = None
    highlights: list[str] = Field(default_factory=list)
    recommend_reason: str | None = None
    weather_info: str | None = None
    total_estimated_cost: float | None = None
    transport_summary: str | None = None
    transport_train_code: str | None = None
    transport_departure_time: str | None = None
    transport_arrival_time: str | None = None
    transport_duration_minutes: int | None = None
    transport_price_text: str | None = None
    hotels: list[PlannerHotelItem] = Field(default_factory=list)
    foods: list[PlannerFoodItem] = Field(default_factory=list)
    daily_plans: list[PlannerDailyPlan] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_payload(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value

        data = dict(value)

        if not data.get("plan_type"):
            data["plan_type"] = "推荐方案"

        summary = data.get("summary")
        if isinstance(summary, dict):
            compact_parts: list[str] = []
            for key, item in summary.items():
                if isinstance(item, str) and item.strip():
                    compact_parts.append(item.strip())
                elif item not in (None, "", [], {}):
                    compact_parts.append(f"{key}: {json.dumps(item, ensure_ascii=False)}")
            data["summary"] = "；".join(compact_parts) if compact_parts else None
        elif isinstance(summary, list):
            data["summary"] = "；".join(str(item).strip() for item in summary if str(item).strip()) or None

        return data


class StructuredPlannerResult(BaseModel):
    recommended_plan_type: str
    recommended_reason: str
    plan: PlannerTravelPlan | None = None
