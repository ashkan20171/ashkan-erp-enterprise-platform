from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class AIEdgeGatewayPolicy(Base):
    __tablename__ = 'ai_edge_gateway_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    strategy: Mapped[str] = mapped_column(String(40), default='geo_latency')
    dns_ttl_seconds: Mapped[int] = mapped_column(Integer, default=30)
    health_threshold: Mapped[float] = mapped_column(Float, default=80)
    latency_threshold_ms: Mapped[float] = mapped_column(Float, default=1200)
    failover_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    edge_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIEdgeGatewayDecision(Base):
    __tablename__ = 'ai_edge_gateway_decisions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    client_country: Mapped[str] = mapped_column(String(80), default='')
    client_region: Mapped[str] = mapped_column(String(80), default='')
    dns_record: Mapped[str] = mapped_column(String(255), default='')
    selected_region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    selected_region: Mapped[str] = mapped_column(String(120), default='')
    reason: Mapped[str] = mapped_column(String(300), default='')
    score: Mapped[float] = mapped_column(Float, default=0)
    candidates: Mapped[dict] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AIEdgeGatewayEvent(Base):
    __tablename__ = 'ai_edge_gateway_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    region_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detail: Mapped[str] = mapped_column(String(700), default='')
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
