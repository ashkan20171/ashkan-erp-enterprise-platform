from datetime import datetime
from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

class SecurityEvent(Base):
    __tablename__ = 'security_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    actor: Mapped[str] = mapped_column(String(80), index=True)
    event_type: Mapped[str] = mapped_column(String(80), index=True)
    severity: Mapped[str] = mapped_column(String(20), default='info')
    ip_address: Mapped[str] = mapped_column(String(64), default='unknown')
    detail: Mapped[str] = mapped_column(String(500), default='')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

class SecurityPolicy(Base):
    __tablename__ = 'security_policy'
    id: Mapped[int] = mapped_column(primary_key=True)
    password_min_length: Mapped[int] = mapped_column(Integer, default=12)
    max_failed_attempts: Mapped[int] = mapped_column(Integer, default=5)
    lockout_minutes: Mapped[int] = mapped_column(Integer, default=15)
    session_minutes: Mapped[int] = mapped_column(Integer, default=60)
    require_mfa: Mapped[bool] = mapped_column(Boolean, default=False)
    password_expiry_days: Mapped[int] = mapped_column(Integer, default=90)
    max_active_sessions: Mapped[int] = mapped_column(Integer, default=5)
    risk_threshold: Mapped[int] = mapped_column(Integer, default=70)
