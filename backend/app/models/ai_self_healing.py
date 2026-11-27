from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AISelfHealingPolicy(Base):
    __tablename__ = 'ai_self_healing_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    error_threshold: Mapped[float] = mapped_column(Float, default=8)
    latency_threshold_ms: Mapped[float] = mapped_column(Float, default=1500)
    recovery_error_threshold: Mapped[float] = mapped_column(Float, default=3)
    cooldown_minutes: Mapped[int] = mapped_column(Integer, default=10)
    require_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AISelfHealingIncident(Base):
    __tablename__ = 'ai_self_healing_incidents'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    region_id: Mapped[int] = mapped_column(Integer, nullable=False)
    failover_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    severity: Mapped[str] = mapped_column(String(20), default='high')
    status: Mapped[str] = mapped_column(String(24), default='detected')
    trigger: Mapped[str] = mapped_column(String(80), default='health_check')
    detail: Mapped[str] = mapped_column(String(700), default='')
    before_state: Mapped[dict] = mapped_column(JSON, default=dict)
    after_state: Mapped[dict] = mapped_column(JSON, default=dict)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
