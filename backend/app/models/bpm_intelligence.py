from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class HumanTask(Base):
    __tablename__ = 'human_tasks'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    node_id: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default='pending')
    assignment_type: Mapped[str] = mapped_column(String(30), default='role')
    assignee: Mapped[str | None] = mapped_column(String(120), nullable=True)
    form_schema: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    form_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class ProcessSLA(Base):
    __tablename__ = 'process_slas'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    node_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    target_minutes: Mapped[int] = mapped_column(Integer, default=1440)
    warning_percent: Mapped[int] = mapped_column(Integer, default=80)
    status: Mapped[str] = mapped_column(String(30), default='on_track')
    warning_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    breached_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class ProcessEscalation(Base):
    __tablename__ = 'process_escalations'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    node_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    level: Mapped[int] = mapped_column(Integer, default=1)
    target_type: Mapped[str] = mapped_column(String(30), default='role')
    target: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str] = mapped_column(Text, default='SLA breach')
    status: Mapped[str] = mapped_column(String(30), default='open')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
