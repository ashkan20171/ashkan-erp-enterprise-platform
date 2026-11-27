from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

class FiscalPeriod(Base):
    __tablename__ = 'fiscal_periods'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    start_date: Mapped[str] = mapped_column(String(10))
    end_date: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(20), default='open')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Account(Base):
    __tablename__ = 'chart_accounts'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    account_type: Mapped[str] = mapped_column(String(30))
    parent_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    normal_balance: Mapped[str] = mapped_column(String(10), default='debit')
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class Journal(Base):
    __tablename__ = 'accounting_journals'
    id: Mapped[int] = mapped_column(primary_key=True)
    journal_no: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    period_id: Mapped[int] = mapped_column(ForeignKey('fiscal_periods.id'), index=True)
    entry_date: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(Text)
    reference_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default='draft')
    created_by: Mapped[str] = mapped_column(String(100))
    posted_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class JournalLine(Base):
    __tablename__ = 'accounting_journal_lines'
    id: Mapped[int] = mapped_column(primary_key=True)
    journal_id: Mapped[int] = mapped_column(ForeignKey('accounting_journals.id'), index=True)
    account_code: Mapped[str] = mapped_column(String(30), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    debit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    credit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    line_no: Mapped[int] = mapped_column(Integer)
