from __future__ import annotations

import re
from typing import Any


class RequestParserService:
    REQUIRED_FIELDS = ("origin", "destination", "departure_date", "days")

    def parse_plan_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "origin": payload.get("origin"),
            "destination": payload.get("destination"),
            "departure_date": payload.get("departure_date"),
            "days": payload.get("days"),
            "budget": payload.get("budget"),
            "preferences": payload.get("preferences", []),
            "pace": payload.get("pace"),
            "hotel_location_preference": payload.get("hotel_location_preference"),
        }

    def parse_replan_instruction(self, instruction: str) -> dict[str, Any]:
        lowered = instruction.strip()
        rerun_nodes = ["planner"]
        if any(keyword in lowered for keyword in ("省钱", "便宜", "预算")):
            rerun_nodes = ["hotel", "transport", "food", "route", "planner"]
        elif any(keyword in lowered for keyword in ("历史", "人文", "景点")):
            rerun_nodes = ["poi", "route", "planner"]
        elif any(keyword in lowered for keyword in ("酒店", "住宿", "附近")):
            rerun_nodes = ["hotel", "route", "planner"]
        elif any(keyword in lowered for keyword in ("美食", "吃饭", "餐厅", "小吃")):
            rerun_nodes = ["food", "planner"]
        elif any(keyword in lowered for keyword in ("轻松", "松弛", "不赶")):
            rerun_nodes = ["poi", "route", "planner"]
        return {
            "instruction": instruction,
            "rerun_nodes": rerun_nodes,
        }

    def find_missing_fields(self, normalized_request: dict[str, Any]) -> list[str]:
        return [field for field in self.REQUIRED_FIELDS if not normalized_request.get(field)]

    def infer_budget_range(self, budget: float | None) -> str | None:
        if budget is None:
            return None
        if budget < 1500:
            return "低预算"
        if budget < 3000:
            return "中预算"
        return "高预算"

    def normalize_hotel_destination(self, destination: str, hotel_preference: str | None) -> str:
        if hotel_preference and hotel_preference.strip():
            return destination
        return destination

    def extract_days_from_text(self, text: str) -> int | None:
        match = re.search(r"(\d+)日游", text)
        if not match:
            return None
        return int(match.group(1))
