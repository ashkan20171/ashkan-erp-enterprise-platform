from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIServingReliabilityPolicy(Base):
    __tablename__ = 'ai_serving_reliability_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    min_replicas: Mapped[int] = mapped_column(Integer, default=1)
    max_replicas: Mapped[int] = mapped_column(Integer, default=10)
    target_latency_ms: Mapped[float] = mapped_column(Float, default=800)
    target_error_rate: Mapped[float] = mapped_column(Float, default=2)
    target_saturation: Mapped[float] = mapped_column(Float, default=70)
    scale_up_step: Mapped[int] = mapped_column(Integer, default=1)
    scale_down_step: Mapped[int] = mapped_column(Integer, default=1)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIServingSLO(Base):
    __tablename__ = 'ai_serving_slos'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    availability_target: Mapped[float] = mapped_column(Float, default=99.9)
    latency_target_ms: Mapped[float] = mapped_column(Float, default=800)
    error_budget_percent: Mapped[float] = mapped_column(Float, default=0.1)
    current_error_rate: Mapped[float] = mapped_column(Float, default=0)
    current_latency_ms: Mapped[float] = mapped_column(Float, default=0)
    compliance: Mapped[str] = mapped_column(String(30), default='healthy')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIServingIncident(Base):
    __tablename__ = 'ai_serving_incidents'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default='medium')
    category: Mapped[str] = mapped_column(String(60), default='reliability')
    status: Mapped[str] = mapped_column(String(30), default='open')
    detail: Mapped[str] = mapped_column(String(600), default='')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIServingFailover(Base):
    __tablename__ = 'ai_serving_failovers'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    fallback_endpoint_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    circuit_state: Mapped[str] = mapped_column(String(20), default='closed')
    failure_threshold: Mapped[int] = mapped_column(Integer, default=3)
    consecutive_failures: Mapped[int] = mapped_column(Integer, default=0)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
