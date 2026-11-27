from datetime import datetime
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

class Incident(Base):
    __tablename__ = 'reliability_incidents'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    service: Mapped[str] = mapped_column(String(80), index=True, default='ERP Core')
    severity: Mapped[str] = mapped_column(String(20), default='medium')
    status: Mapped[str] = mapped_column(String(20), default='open', index=True)
    owner: Mapped[str] = mapped_column(String(80), default='unassigned')
    description: Mapped[str] = mapped_column(Text, default='')
    resolution: Mapped[str] = mapped_column(Text, default='')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class SLOTarget(Base):
    __tablename__ = 'reliability_slo_targets'
    id: Mapped[int] = mapped_column(primary_key=True)
    service: Mapped[str] = mapped_column(String(80), unique=True)
    availability_target: Mapped[int] = mapped_column(Integer, default=99)
    response_time_target_ms: Mapped[int] = mapped_column(Integer, default=500)
    error_budget_percent: Mapped[int] = mapped_column(Integer, default=1)
