from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

class SalesInvoice(Base):
    __tablename__ = 'sales_invoices'
    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_no: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey('sales_orders.id'), index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey('customers.id'), index=True)
    total: Mapped[Decimal] = mapped_column(Numeric(18,2))
    paid: Mapped[Decimal] = mapped_column(Numeric(18,2), default=0)
    status: Mapped[str] = mapped_column(String(30), default='open')
    created_by: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class CustomerPayment(Base):
    __tablename__ = 'customer_payments'
    id: Mapped[int] = mapped_column(primary_key=True)
    payment_no: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey('sales_invoices.id'), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18,2))
    method: Mapped[str] = mapped_column(String(40), default='bank')
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_by: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
