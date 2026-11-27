from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIAutonomousTrafficPolicy(Base):
    __tablename__ = 'ai_autonomous_traffic_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    autonomy_mode: Mapped[str] = mapped_column(String(24), default='approval')
    min_confidence: Mapped[float] = mapped_column(Float, default=85)
    max_risk: Mapped[str] = mapped_column(String(20), default='medium')
    cooldown_minutes: Mapped[int] = mapped_column(Integer, default=15)
    max_weight_change: Mapped[float] = mapped_column(Float, default=20)
    rollback_error_threshold: Mapped[float] = mapped_column(Float, default=8)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIAutonomousTrafficAction(Base):
    __tablename__ = 'ai_autonomous_traffic_actions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(40), default='rebalance')
    status: Mapped[str] = mapped_column(String(24), default='simulated')
    from_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    to_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0)
    risk: Mapped[str] = mapped_column(String(20), default='low')
    reason: Mapped[str] = mapped_column(String(700), default='')
    before_state: Mapped[dict] = mapped_column(JSON, default=dict)
    after_state: Mapped[dict] = mapped_column(JSON, default=dict)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
