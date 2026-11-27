from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIResiliencePolicy(Base):
    __tablename__ = 'ai_resilience_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    environment: Mapped[str] = mapped_column(String(24), default='simulation')
    allowed_faults: Mapped[list] = mapped_column(JSON, default=list)
    allowed_region_ids: Mapped[list] = mapped_column(JSON, default=list)
    max_intensity: Mapped[float] = mapped_column(Float, default=25)
    max_blast_radius: Mapped[float] = mapped_column(Float, default=10)
    require_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    rto_target_seconds: Mapped[int] = mapped_column(Integer, default=300)
    rpo_target_seconds: Mapped[int] = mapped_column(Integer, default=60)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIChaosExperiment(Base):
    __tablename__ = 'ai_chaos_experiments'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(ForeignKey('ai_resilience_policies.id'), nullable=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    fault_type: Mapped[str] = mapped_column(String(40), nullable=False)
    target_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    intensity: Mapped[float] = mapped_column(Float, default=10)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=60)
    blast_radius: Mapped[float] = mapped_column(Float, default=5)
    status: Mapped[str] = mapped_column(String(30), default='draft')
    simulation_only: Mapped[bool] = mapped_column(Boolean, default=True)
    baseline: Mapped[dict] = mapped_column(JSON, default=dict)
    results: Mapped[dict] = mapped_column(JSON, default=dict)
    safety_checks: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class AIResilienceDrill(Base):
    __tablename__ = 'ai_resilience_drills'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    drill_type: Mapped[str] = mapped_column(String(40), default='regional_failover')
    status: Mapped[str] = mapped_column(String(24), default='completed')
    rto_seconds: Mapped[float] = mapped_column(Float, default=0)
    rpo_seconds: Mapped[float] = mapped_column(Float, default=0)
    target_rto_seconds: Mapped[int] = mapped_column(Integer, default=300)
    target_rpo_seconds: Mapped[int] = mapped_column(Integer, default=60)
    score: Mapped[float] = mapped_column(Float, default=0)
    findings: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
