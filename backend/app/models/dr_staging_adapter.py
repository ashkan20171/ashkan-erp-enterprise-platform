from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Float
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DRStagingAdapterExecution(Base):
    __tablename__ = 'dr_staging_adapter_executions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey('disaster_recovery_runs.id'), nullable=False, index=True)
    adapter: Mapped[str] = mapped_column(String(40), nullable=False, default='sqlite_staging_restore')
    target_environment: Mapped[str] = mapped_column(String(24), nullable=False, default='staging')
    target_reference: Mapped[str] = mapped_column(String(255), nullable=False, default='')
    status: Mapped[str] = mapped_column(String(24), nullable=False, default='pending')
    approved_by: Mapped[str] = mapped_column(String(120), nullable=False, default='')
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    result: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
