from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

class YearEndClosing(Base):
    __tablename__ = 'year_end_closings'
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey('fiscal_periods.id'), unique=True, index=True)
    closing_journal_id: Mapped[int | None] = mapped_column(ForeignKey('accounting_journals.id'), nullable=True)
    retained_earnings_code: Mapped[str] = mapped_column(String(30), default='3200')
    status: Mapped[str] = mapped_column(String(20), default='completed')
    notes: Mapped[str] = mapped_column(Text, default='')
    created_by: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class IdempotencyKey(Base):
    __tablename__ = 'accounting_idempotency_keys'
    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    operation: Mapped[str] = mapped_column(String(80))
    reference_id: Mapped[str] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
