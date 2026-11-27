from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIGlobalLBPolicy(Base):
    __tablename__ = 'ai_global_lb_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    strategy: Mapped[str] = mapped_column(String(40), default='geo_latency')
    sticky_sessions: Mapped[bool] = mapped_column(Boolean, default=True)
    active_active: Mapped[bool] = mapped_column(Boolean, default=True)
    failback_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    latency_weight: Mapped[float] = mapped_column(Float, default=0.5)
    capacity_weight: Mapped[float] = mapped_column(Float, default=0.3)
    health_weight: Mapped[float] = mapped_column(Float, default=0.2)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIGlobalRoutingDecision(Base):
    __tablename__ = 'ai_global_routing_decisions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_region: Mapped[str] = mapped_column(String(80), default='')
    source_country: Mapped[str] = mapped_column(String(80), default='')
    selected_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    selected_region: Mapped[str] = mapped_column(String(120), default='')
    reason: Mapped[str] = mapped_column(String(300), default='')
    score: Mapped[float] = mapped_column(Float, default=0)
    candidates: Mapped[dict] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
