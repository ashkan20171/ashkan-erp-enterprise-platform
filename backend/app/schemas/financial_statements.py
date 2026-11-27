from decimal import Decimal
from pydantic import BaseModel

class StatementLine(BaseModel):
    account_code: str
    account_name: str
    amount: Decimal

class FinancialStatements(BaseModel):
    period_id: int
    period_name: str
    revenue: list[StatementLine]
    expenses: list[StatementLine]
    assets: list[StatementLine]
    liabilities: list[StatementLine]
    equity: list[StatementLine]
    total_revenue: Decimal
    total_expenses: Decimal
    net_income: Decimal
    total_assets: Decimal
    total_liabilities: Decimal
    total_equity: Decimal
    balanced: bool

class CashFlowSummary(BaseModel):
    period_id: int
    opening_cash: Decimal
    inflow: Decimal
    outflow: Decimal
    net_cash_change: Decimal
    closing_cash: Decimal
