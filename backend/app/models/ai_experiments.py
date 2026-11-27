from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIExperiment(Base):
    __tablename__ = 'ai_experiments'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    champion_version_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    challenger_version_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default='draft')
    traffic_percent: Mapped[float] = mapped_column(Float, default=10)
    auto_rollback: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIExperimentRun(Base):
    __tablename__ = 'ai_experiment_runs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    experiment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    champion_score: Mapped[float] = mapped_column(Float, default=0)
    challenger_score: Mapped[float] = mapped_column(Float, default=0)
    champion_latency_ms: Mapped[float] = mapped_column(Float, default=0)
    challenger_latency_ms: Mapped[float] = mapped_column(Float, default=0)
    decision: Mapped[str] = mapped_column(String(40), default='monitor')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
