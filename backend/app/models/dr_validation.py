from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DRValidationPolicy(Base):
    __tablename__ = 'dr_validation_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    interval_hours: Mapped[int] = mapped_column(Integer, default=24)
    max_backup_age_hours: Mapped[int] = mapped_column(Integer, default=24)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    require_approval: Mapped[bool] = mapped_column(Boolean, default=False)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    next_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class DRValidationExecution(Base):
    __tablename__ = 'dr_validation_executions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(ForeignKey('dr_validation_policies.id'), nullable=True, index=True)
    backup_file: Mapped[str] = mapped_column(String(255), nullable=False)
    backup_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default='pending')
    format: Mapped[str] = mapped_column(String(24), default='unknown')
    rto_seconds: Mapped[float] = mapped_column(Float, default=0)
    rpo_seconds: Mapped[float] = mapped_column(Float, default=0)
    source_table_count: Mapped[int] = mapped_column(Integer, default=0)
    restored_table_count: Mapped[int] = mapped_column(Integer, default=0)
    source_row_count: Mapped[int] = mapped_column(Integer, default=0)
    restored_row_count: Mapped[int] = mapped_column(Integer, default=0)
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    executed_by: Mapped[str] = mapped_column(String(120), default='system')
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
