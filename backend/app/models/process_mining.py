from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class ProcessMiningSnapshot(Base):
    __tablename__ = 'process_mining_snapshots'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    process_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conformance_score: Mapped[float] = mapped_column(Float, default=100)
    cycle_time_minutes: Mapped[float] = mapped_column(Float, default=0)
    variants: Mapped[list] = mapped_column(JSON, nullable=False)
    bottlenecks: Mapped[list] = mapped_column(JSON, nullable=False)
    anomalies: Mapped[list] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class DigitalTwinScenario(Base):
    __tablename__ = 'digital_twin_scenarios'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    input_data: Mapped[dict] = mapped_column(JSON, nullable=False)
    result: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
