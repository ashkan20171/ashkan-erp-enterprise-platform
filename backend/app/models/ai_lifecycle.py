from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIModelLifecycle(Base):
    __tablename__ = 'ai_model_lifecycle'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version: Mapped[str] = mapped_column(String(80), default='1.0.0')
    owner: Mapped[str] = mapped_column(String(160), default='AI Governance')
    status: Mapped[str] = mapped_column(String(40), default='draft')
    approval_status: Mapped[str] = mapped_column(String(40), default='pending')
    deployment_environment: Mapped[str] = mapped_column(String(40), default='staging')
    approved_by: Mapped[str | None] = mapped_column(String(160), nullable=True)
    deployed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIDriftMonitor(Base):
    __tablename__ = 'ai_drift_monitors'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    drift_score: Mapped[float] = mapped_column(Float, default=0)
    bias_score: Mapped[float] = mapped_column(Float, default=0)
    data_quality_score: Mapped[float] = mapped_column(Float, default=100)
    threshold: Mapped[float] = mapped_column(Float, default=30)
    status: Mapped[str] = mapped_column(String(30), default='healthy')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIIncident(Base):
    __tablename__ = 'ai_incidents'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default='model')
    severity: Mapped[str] = mapped_column(String(30), default='medium')
    status: Mapped[str] = mapped_column(String(30), default='open')
    root_cause: Mapped[str] = mapped_column(String(500), default='')
    containment: Mapped[str] = mapped_column(String(500), default='')
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
