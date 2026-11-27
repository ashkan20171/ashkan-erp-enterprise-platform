from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIAutonomyPolicy(Base):
    __tablename__ = 'ai_autonomy_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    action_type: Mapped[str] = mapped_column(String(120), nullable=False)
    max_risk_score: Mapped[float] = mapped_column(Float, default=30)
    min_confidence: Mapped[float] = mapped_column(Float, default=75)
    require_human: Mapped[bool] = mapped_column(Boolean, default=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIAutonomyAction(Base):
    __tablename__ = 'ai_autonomy_actions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    decision_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action_type: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default='simulated')
    risk_score: Mapped[float] = mapped_column(Float, default=0)
    confidence: Mapped[float] = mapped_column(Float, default=0)
    guardrail_result: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
