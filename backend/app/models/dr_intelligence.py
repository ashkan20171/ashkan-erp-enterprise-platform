from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DRRiskAssessment(Base):
    __tablename__ = 'dr_risk_assessments'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    readiness_score: Mapped[float] = mapped_column(Float, default=0)
    failure_probability: Mapped[float] = mapped_column(Float, default=0)
    rto_breach_probability: Mapped[float] = mapped_column(Float, default=0)
    rpo_breach_probability: Mapped[float] = mapped_column(Float, default=0)
    risk_level: Mapped[str] = mapped_column(String(20), default='low')
    forecast_window_hours: Mapped[int] = mapped_column(Integer, default=168)
    findings: Mapped[list] = mapped_column(JSON, default=list)
    recommendations: Mapped[list] = mapped_column(JSON, default=list)
    service_priorities: Mapped[list] = mapped_column(JSON, default=list)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
