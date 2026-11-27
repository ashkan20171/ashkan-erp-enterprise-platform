from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIEdgeOptimizationPolicy(Base):
    __tablename__ = 'ai_edge_optimization_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    objective: Mapped[str] = mapped_column(String(40), default='balanced')
    latency_weight: Mapped[float] = mapped_column(Float, default=40)
    capacity_weight: Mapped[float] = mapped_column(Float, default=30)
    error_weight: Mapped[float] = mapped_column(Float, default=20)
    cost_weight: Mapped[float] = mapped_column(Float, default=10)
    prediction_window_minutes: Mapped[int] = mapped_column(Integer, default=30)
    auto_apply: Mapped[bool] = mapped_column(Boolean, default=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIEdgeTrafficForecast(Base):
    __tablename__ = 'ai_edge_traffic_forecasts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    current_traffic: Mapped[float] = mapped_column(Float, default=0)
    predicted_traffic: Mapped[float] = mapped_column(Float, default=0)
    confidence: Mapped[float] = mapped_column(Float, default=0)
    horizon_minutes: Mapped[int] = mapped_column(Integer, default=30)
    risk: Mapped[str] = mapped_column(String(20), default='low')
    factors: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIEdgeOptimizationDecision(Base):
    __tablename__ = 'ai_edge_optimization_decisions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    from_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    to_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    score: Mapped[float] = mapped_column(Float, default=0)
    reason: Mapped[str] = mapped_column(String(500), default='')
    applied: Mapped[bool] = mapped_column(Boolean, default=False)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
