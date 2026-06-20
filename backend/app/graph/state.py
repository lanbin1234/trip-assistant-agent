from __future__ import annotations

from typing import Any, TypedDict

from app.models.travel import DailyPlan, FoodInfo, HotelInfo, PoiInfo, TravelPlan, TransportOption


class TripState(TypedDict, total=False):
    session_id: str
    request_id: str
    user_id: str | None
    messages: list[dict[str, Any]]
    current_step: str | None
    missing_fields: list[str]
    normalized_request: dict[str, Any] | None
    replan_instruction: str | None
    tool_call_round: int
    tool_call_count: int
    transport_options: list[TransportOption]
    poi_candidates: list[PoiInfo]
    hotel_candidates: list[HotelInfo]
    food_candidates: list[FoodInfo]
    weather_info: dict[str, Any] | None
    route_candidates: list[dict[str, Any]]
    candidate_plans: list[TravelPlan]
    recommended_plan: TravelPlan | None
    selected_plan_id: str | None
    final_plan: TravelPlan | None
    warnings: list[str]
    errors: list[str]
    module_status: dict[str, Any]
    tool_results_cache: dict[str, Any]
    context_summary: str | None
    api_response: dict[str, Any] | None
    enabled_agents: list[str]
    task_plan: dict[str, Any] | None


def create_initial_state(
    *,
    session_id: str,
    request_id: str,
    user_id: str | None = None,
    messages: list[dict[str, Any]] | None = None,
) -> TripState:
    return {
        "session_id": session_id,
        "request_id": request_id,
        "user_id": user_id,
        "messages": messages or [],
        "current_step": "created",
        "missing_fields": [],
        "normalized_request": None,
        "replan_instruction": None,
        "tool_call_round": 0,
        "tool_call_count": 0,
        "transport_options": [],
        "poi_candidates": [],
        "hotel_candidates": [],
        "food_candidates": [],
        "weather_info": None,
        "route_candidates": [],
        "candidate_plans": [],
        "recommended_plan": None,
        "selected_plan_id": None,
        "final_plan": None,
        "warnings": [],
        "errors": [],
        "module_status": {},
        "tool_results_cache": {},
        "context_summary": None,
        "api_response": None,
        "enabled_agents": [],
        "task_plan": None,
    }
