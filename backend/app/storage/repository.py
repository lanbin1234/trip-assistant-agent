from __future__ import annotations

import json

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.travel import TravelPlan, TripRequestInput
from app.storage.tables import (
    ChatSessionRecord,
    TripPlanRecord,
    TripRequestRecord,
    UserPreferenceSnapshotRecord,
)


class TripRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert_chat_session(
        self,
        *,
        session_id: str,
        user_id: str | None,
        context_summary: str | None,
    ) -> None:
        record = await self.session.get(ChatSessionRecord, session_id)
        if record is None:
            record = ChatSessionRecord(
                id=session_id,
                user_id=user_id,
                last_context_summary=context_summary,
            )
            self.session.add(record)
        else:
            record.user_id = user_id
            record.last_context_summary = context_summary

    async def save_trip_request(
        self,
        *,
        request_id: str,
        payload: TripRequestInput,
        replan_from_request_id: str | None = None,
    ) -> None:
        record = TripRequestRecord(
            id=request_id,
            session_id=payload.session_id or request_id,
            origin=payload.origin,
            destination=payload.destination,
            departure_date=payload.departure_date,
            days=payload.days,
            budget=payload.budget,
            preferences_json=json.dumps(payload.preferences, ensure_ascii=False),
            pace=payload.pace,
            hotel_location_preference=payload.hotel_location_preference,
            replan_from_request_id=replan_from_request_id,
        )
        self.session.add(record)

    async def save_trip_plans(
        self,
        *,
        request_id: str,
        plans: list[TravelPlan],
        recommended_plan_id: str | None,
    ) -> None:
        for plan in plans:
            self.session.add(
                TripPlanRecord(
                    id=plan.plan_id,
                    request_id=request_id,
                    plan_type=plan.plan_type,
                    is_recommended=plan.plan_id == recommended_plan_id,
                    recommend_reason=plan.recommend_reason,
                    total_estimated_cost=plan.total_estimated_cost,
                    plan_data_json=plan.model_dump_json(),
                )
            )

    async def upsert_preference_snapshot(
        self,
        *,
        snapshot_id: str,
        user_id: str | None,
        session_id: str,
        themes: list[str],
        budget_range: str | None,
        pace: str | None,
        hotel_location: str | None,
        notes: str | None = None,
    ) -> None:
        record = await self.session.get(UserPreferenceSnapshotRecord, snapshot_id)
        if record is None:
            record = UserPreferenceSnapshotRecord(
                id=snapshot_id,
                user_id=user_id,
                session_id=session_id,
                preferred_themes_json=json.dumps(themes, ensure_ascii=False),
                preferred_budget_range=budget_range,
                preferred_pace=pace,
                preferred_hotel_location=hotel_location,
                notes=notes,
            )
            self.session.add(record)
        else:
            record.preferred_themes_json = json.dumps(themes, ensure_ascii=False)
            record.preferred_budget_range = budget_range
            record.preferred_pace = pace
            record.preferred_hotel_location = hotel_location
            record.notes = notes

    async def get_plans_by_request_id(self, request_id: str) -> list[TravelPlan]:
        stmt = select(TripPlanRecord).where(TripPlanRecord.request_id == request_id)
        result = await self.session.execute(stmt)
        rows = result.scalars().all()
        return [TravelPlan.model_validate_json(row.plan_data_json) for row in rows]

    async def get_trip_request_by_id(self, request_id: str) -> TripRequestRecord | None:
        return await self.session.get(TripRequestRecord, request_id)

    async def list_trip_requests_by_session_id(self, session_id: str, limit: int = 10) -> list[TripRequestRecord]:
        stmt = (
            select(TripRequestRecord)
            .where(TripRequestRecord.session_id == session_id)
            .order_by(desc(TripRequestRecord.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_plan_by_id(self, plan_id: str) -> TravelPlan | None:
        row = await self.session.get(TripPlanRecord, plan_id)
        if row is None:
            return None
        return TravelPlan.model_validate_json(row.plan_data_json)
