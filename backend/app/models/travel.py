from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class GeoPoint(BaseModel):
    longitude: float
    latitude: float


class LocationInfo(BaseModel):
    name: str
    address: str
    city: str | None = None
    district: str | None = None
    geo: GeoPoint | None = None


class PriceInfo(BaseModel):
    amount: float | None = None
    currency: str = "CNY"
    description: str | None = None


class TimeRange(BaseModel):
    start: str | None = None
    end: str | None = None


class BasePlace(BaseModel):
    name: str
    address: str | None = None
    location: GeoPoint | None = None
    description: str | None = None
    rating: float | None = None
    images: list[str] = Field(default_factory=list)
    source: str | None = None


class PoiInfo(BasePlace):
    visit_duration_hours: float | None = None
    opening_hours: str | None = None
    ticket_price: PriceInfo | None = None
    category: str | None = None
    tags: list[str] = Field(default_factory=list)


class HotelInfo(BasePlace):
    price_per_night: PriceInfo | None = None
    star_rating: str | None = None
    distance_to_station: float | None = None
    distance_to_core_area: float | None = None
    hotel_tags: list[str] = Field(default_factory=list)


class FoodInfo(BasePlace):
    avg_price_per_person: PriceInfo | None = None
    food_type: str | None = None
    recommended_dishes: list[str] = Field(default_factory=list)
    business_hours: str | None = None


class TransportOption(BaseModel):
    transport_type: str
    from_name: str
    to_name: str
    departure_time: str | None = None
    arrival_time: str | None = None
    duration_minutes: int | None = None
    price: PriceInfo | None = None
    transfer_count: int | None = None
    train_code: str | None = None
    summary: str | None = None


class RouteStep(BaseModel):
    from_place: str
    to_place: str
    transport_mode: str | None = None
    duration_minutes: int | None = None
    distance_meters: int | None = None
    instruction: str | None = None


class VisitOrderItem(BaseModel):
    order: int
    poi: PoiInfo
    arrival_time: str | None = None
    leave_time: str | None = None
    stay_duration_minutes: int | None = None
    notes: str | None = None


class DailyPlan(BaseModel):
    day_index: int
    date: str
    theme: str | None = None
    day_summary: str | None = None
    area_hint: str | None = None
    hotel: HotelInfo | None = None
    pois: list[PoiInfo] = Field(default_factory=list)
    visit_order: list[VisitOrderItem] = Field(default_factory=list)
    route_steps: list[RouteStep] = Field(default_factory=list)
    food_recommendations: list[FoodInfo] = Field(default_factory=list)
    morning_plan: list[str] = Field(default_factory=list)
    afternoon_plan: list[str] = Field(default_factory=list)
    evening_plan: list[str] = Field(default_factory=list)
    meal_plan: list[str] = Field(default_factory=list)
    transport_advice: str | None = None
    weather_summary: str | None = None
    tips: list[str] = Field(default_factory=list)
    estimated_cost: float | None = None


class TravelPlan(BaseModel):
    plan_id: str
    plan_type: str
    summary: str | None = None
    highlights: list[str] = Field(default_factory=list)
    origin: str
    destination: str
    departure_date: str
    days: int
    budget: float | None = None
    preferences: list[str] = Field(default_factory=list)
    pace: str | None = None
    hotel_preference: str | None = None
    transport_option: TransportOption | None = None
    hotel_options: list[HotelInfo] = Field(default_factory=list)
    food_options: list[FoodInfo] = Field(default_factory=list)
    daily_plans: list[DailyPlan] = Field(default_factory=list)
    weather_info: str | None = None
    total_estimated_cost: float | None = None
    recommend_reason: str | None = None


class TravelPlanResult(BaseModel):
    plans: list[TravelPlan] = Field(default_factory=list)
    recommended_plan_type: str
    recommended_reason: str


class TripRequestInput(BaseModel):
    origin: str
    destination: str
    departure_date: str
    days: int = Field(ge=1, le=3)
    budget: float | None = None
    preferences: list[str] = Field(default_factory=list)
    pace: str | None = None
    hotel_location_preference: str | None = None
    user_id: str | None = None
    session_id: str | None = None
    request_id: str | None = None
    instruction: str | None = None


class TripPlanResponse(BaseModel):
    status: str = "success"
    request_id: str
    session_id: str | None = None
    recommended_plan_type: str
    recommended_reason: str
    plans: list[TravelPlan] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    module_status: dict[str, Any] = Field(default_factory=dict)
    raw: dict[str, Any] | None = None
