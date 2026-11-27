from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIGlobalRegion(Base):
    __tablename__ = 'ai_global_regions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    country: Mapped[str] = mapped_column(String(80), default='')
    continent: Mapped[str] = mapped_column(String(80), default='')
    latitude: Mapped[float] = mapped_column(Float, default=0)
    longitude: Mapped[float] = mapped_column(Float, default=0)
    endpoint_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight: Mapped[float] = mapped_column(Float, default=0)
    health: Mapped[str] = mapped_column(String(20), default='healthy')
    latency_ms: Mapped[float] = mapped_column(Float, default=0)
    error_rate: Mapped[float] = mapped_column(Float, default=0)
    capacity: Mapped[float] = mapped_column(Float, default=100)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIGlobalTrafficPolicy(Base):
    __tablename__ = 'ai_global_traffic_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    strategy: Mapped[str] = mapped_column(String(40), default='weighted')
    health_threshold: Mapped[float] = mapped_column(Float, default=80)
    latency_threshold_ms: Mapped[float] = mapped_column(Float, default=1200)
    error_threshold: Mapped[float] = mapped_column(Float, default=5)
    failover_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIGlobalTrafficEvent(Base):
    __tablename__ = 'ai_global_traffic_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    from_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    to_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detail: Mapped[str] = mapped_column(String(700), default='')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
