from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIDecision(Base):
    __tablename__ = 'ai_decisions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    decision_type: Mapped[str] = mapped_column(String(60), nullable=False)
    context: Mapped[dict] = mapped_column(JSON, nullable=False)
    recommendation: Mapped[dict] = mapped_column(JSON, nullable=False)
    action: Mapped[str | None] = mapped_column(String(120), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0)
    risk_score: Mapped[float] = mapped_column(Float, default=0)
    human_required: Mapped[bool] = mapped_column(default=True)
    status: Mapped[str] = mapped_column(String(30), default='proposed')
    override_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIGuardrail(Base):
    __tablename__ = 'ai_guardrails'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    action_type: Mapped[str] = mapped_column(String(120), nullable=False)
    max_risk_score: Mapped[float] = mapped_column(Float, default=30)
    requires_human: Mapped[bool] = mapped_column(default=True)
    enabled: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
