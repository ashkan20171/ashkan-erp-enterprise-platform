from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIModelVersion(Base):
    __tablename__ = 'ai_model_versions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version: Mapped[str] = mapped_column(String(80), nullable=False)
    artifact_uri: Mapped[str] = mapped_column(String(500), default='')
    status: Mapped[str] = mapped_column(String(40), default='registered')
    evaluation_score: Mapped[float] = mapped_column(Float, default=0)
    created_by: Mapped[str] = mapped_column(String(160), default='AI Platform')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIModelDeployment(Base):
    __tablename__ = 'ai_model_deployments'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version_id: Mapped[int] = mapped_column(Integer, nullable=False)
    environment: Mapped[str] = mapped_column(String(40), default='staging')
    strategy: Mapped[str] = mapped_column(String(40), default='standard')
    traffic_percent: Mapped[float] = mapped_column(Float, default=100)
    status: Mapped[str] = mapped_column(String(40), default='active')
    deployed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    rollback_of: Mapped[int | None] = mapped_column(Integer, nullable=True)

class AIModelEvaluation(Base):
    __tablename__ = 'ai_model_evaluations'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version_id: Mapped[int] = mapped_column(Integer, nullable=False)
    accuracy: Mapped[float] = mapped_column(Float, default=0)
    safety: Mapped[float] = mapped_column(Float, default=0)
    latency_ms: Mapped[float] = mapped_column(Float, default=0)
    drift_score: Mapped[float] = mapped_column(Float, default=0)
    overall_score: Mapped[float] = mapped_column(Float, default=0)
    decision: Mapped[str] = mapped_column(String(30), default='review')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
