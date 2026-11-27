from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DisasterRecoveryPlan(Base):
    __tablename__ = 'disaster_recovery_plans'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(String(700), default='')
    environment: Mapped[str] = mapped_column(String(24), default='simulation')
    target_rto_seconds: Mapped[int] = mapped_column(Integer, default=900)
    target_rpo_seconds: Mapped[int] = mapped_column(Integer, default=300)
    require_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    steps: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class DisasterRecoveryRun(Base):
    __tablename__ = 'disaster_recovery_runs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey('disaster_recovery_plans.id'), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default='pending_approval')
    mode: Mapped[str] = mapped_column(String(24), default='simulation')
    backup_file: Mapped[str] = mapped_column(String(255), default='')
    backup_sha256: Mapped[str] = mapped_column(String(64), default='')
    preflight: Mapped[dict] = mapped_column(JSON, default=dict)
    results: Mapped[dict] = mapped_column(JSON, default=dict)
    rto_seconds: Mapped[float] = mapped_column(Float, default=0)
    rpo_seconds: Mapped[float] = mapped_column(Float, default=0)
    approved_by: Mapped[str] = mapped_column(String(120), default='')
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class DisasterRecoveryStepRun(Base):
    __tablename__ = 'disaster_recovery_step_runs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey('disaster_recovery_runs.id'), nullable=False, index=True)
    step_key: Mapped[str] = mapped_column(String(50), nullable=False)
    step_name: Mapped[str] = mapped_column(String(120), nullable=False)
    sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default='pending')
    detail: Mapped[str] = mapped_column(String(700), default='')
    duration_seconds: Mapped[float] = mapped_column(Float, default=0)
    checks: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
