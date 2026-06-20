from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.database import Base


class ChatSessionRecord(Base):
    __tablename__ = "chat_session"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_context_summary: Mapped[str | None] = mapped_column(Text, nullable=True)


class TripRequestRecord(Base):
    __tablename__ = "trip_request"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("chat_session.id"))
    origin: Mapped[str] = mapped_column(String(128))
    destination: Mapped[str] = mapped_column(String(128))
    departure_date: Mapped[str] = mapped_column(String(32))
    days: Mapped[int] = mapped_column(Integer)
    budget: Mapped[float | None] = mapped_column(Float, nullable=True)
    preferences_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    pace: Mapped[str | None] = mapped_column(String(64), nullable=True)
    hotel_location_preference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    replan_from_request_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TripPlanRecord(Base):
    __tablename__ = "trip_plan"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("trip_request.id"))
    plan_type: Mapped[str] = mapped_column(String(64))
    is_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    recommend_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_estimated_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    plan_data_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class UserPreferenceSnapshotRecord(Base):
    __tablename__ = "user_preference_snapshot"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    session_id: Mapped[str] = mapped_column(String(64))
    preferred_themes_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    preferred_budget_range: Mapped[str | None] = mapped_column(String(128), nullable=True)
    preferred_pace: Mapped[str | None] = mapped_column(String(64), nullable=True)
    preferred_hotel_location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

