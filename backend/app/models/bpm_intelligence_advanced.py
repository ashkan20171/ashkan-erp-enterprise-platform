from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class TaskDelegation(Base):
    __tablename__ = 'task_delegations'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey('human_tasks.id', ondelete='CASCADE'), nullable=False)
    from_user: Mapped[str] = mapped_column(String(120), nullable=False)
    to_user: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class ApprovalPolicy(Base):
    __tablename__ = 'approval_policies'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    node_id: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    mode: Mapped[str] = mapped_column(String(30), default='single')
    required_count: Mapped[int] = mapped_column(Integer, default=1)
    approver_role: Mapped[str | None] = mapped_column(String(80), nullable=True)
    delegation_allowed: Mapped[bool] = mapped_column(Boolean, default=True)
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
