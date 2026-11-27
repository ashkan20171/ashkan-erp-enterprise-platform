from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DRRecoveryRunbook(Base):
    __tablename__ = 'dr_recovery_runbooks'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    incident_type: Mapped[str] = mapped_column(String(40), default='regional_outage')
    status: Mapped[str] = mapped_column(String(24), default='draft')
    approval_required: Mapped[bool] = mapped_column(Boolean, default=True)
    approved_by: Mapped[str] = mapped_column(String(120), default='')
    steps: Mapped[list] = mapped_column(JSON, default=list)
    dependencies: Mapped[dict] = mapped_column(JSON, default=dict)
    resource_estimate: Mapped[dict] = mapped_column(JSON, default=dict)
    estimated_rto_seconds: Mapped[int] = mapped_column(Integer, default=0)
    estimated_rpo_seconds: Mapped[int] = mapped_column(Integer, default=0)
    source_assessment_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class DRRunbookSimulation(Base):
    __tablename__ = 'dr_runbook_simulations'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    runbook_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    scenario: Mapped[str] = mapped_column(String(40), default='regional_outage')
    status: Mapped[str] = mapped_column(String(24), default='simulated')
    estimated_rto_seconds: Mapped[int] = mapped_column(Integer, default=0)
    estimated_rpo_seconds: Mapped[int] = mapped_column(Integer, default=0)
    cpu_cores: Mapped[float] = mapped_column(Float, default=0)
    memory_gb: Mapped[float] = mapped_column(Float, default=0)
    storage_gb: Mapped[float] = mapped_column(Float, default=0)
    findings: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
