from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIServiceEndpoint(Base):
    __tablename__ = 'ai_service_endpoints'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    model_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    environment: Mapped[str] = mapped_column(String(40), default='production')
    strategy: Mapped[str] = mapped_column(String(40), default='standard')
    traffic_percent: Mapped[float] = mapped_column(Float, default=100)
    replicas: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(40), default='healthy')
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    endpoint_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIServingProbe(Base):
    __tablename__ = 'ai_serving_probes'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    latency_ms: Mapped[float] = mapped_column(Float, default=0)
    error_rate: Mapped[float] = mapped_column(Float, default=0)
    saturation: Mapped[float] = mapped_column(Float, default=0)
    health: Mapped[str] = mapped_column(String(40), default='healthy')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIServingAction(Base):
    __tablename__ = 'ai_serving_actions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    detail: Mapped[str] = mapped_column(String(500), default='')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
