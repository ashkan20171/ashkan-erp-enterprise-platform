from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class ProcessDefinition(Base):
    __tablename__ = 'process_definitions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    event_pattern: Mapped[str] = mapped_column(String(160), nullable=False)
    execution_mode: Mapped[str] = mapped_column(String(20), default='sequential')
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    sla_minutes: Mapped[int] = mapped_column(Integer, default=1440)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    graph: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    designer_version: Mapped[str] = mapped_column(String(20), default='1.0')
    max_retry_attempts: Mapped[int] = mapped_column(Integer, default=3)
    escalation_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    stages = relationship('ProcessStage', back_populates='process', cascade='all, delete-orphan')

class ProcessStage(Base):
    __tablename__ = 'process_stages'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    process_id: Mapped[int] = mapped_column(ForeignKey('process_definitions.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    stage_order: Mapped[int] = mapped_column(Integer, default=1)
    stage_type: Mapped[str] = mapped_column(String(30), default='approval')
    approver_role: Mapped[str] = mapped_column(String(80), default='manager')
    timeout_minutes: Mapped[int] = mapped_column(Integer, default=1440)
    escalation_role: Mapped[str | None] = mapped_column(String(80), nullable=True)
    condition: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    action_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    process = relationship('ProcessDefinition', back_populates='stages')

class ProcessInstance(Base):
    __tablename__ = 'process_instances'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    process_id: Mapped[int] = mapped_column(ForeignKey('process_definitions.id'), nullable=False)
    event_id: Mapped[str] = mapped_column(String(120), nullable=False)
    event_type: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default='running')
    current_stage: Mapped[int] = mapped_column(Integer, default=1)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    due_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    context: Mapped[dict | None] = mapped_column(JSON, nullable=True)

class ProcessApproval(Base):
    __tablename__ = 'process_approvals'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    stage_id: Mapped[int | None] = mapped_column(ForeignKey('process_stages.id'), nullable=True)
    node_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default='pending')
    decision_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    escalated: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ProcessNodeExecution(Base):
    __tablename__ = 'process_node_executions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    node_id: Mapped[str] = mapped_column(String(120), nullable=False)
    node_type: Mapped[str] = mapped_column(String(40), nullable=False)
    branch_key: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default='completed')
    attempt: Mapped[int] = mapped_column(Integer, default=1)
    detail: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class ProcessSubprocessRun(Base):
    __tablename__ = 'process_subprocess_runs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    child_instance_id: Mapped[int] = mapped_column(ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False)
    node_id: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default='running')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
