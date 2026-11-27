from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field

class AccountOut(BaseModel):
    id: int; code: str; name: str; account_type: str; parent_code: str|None; normal_balance: str; active: bool
    model_config = {'from_attributes': True}

class PeriodOut(BaseModel):
    id: int; code: str; name: str; start_date: str; end_date: str; status: str
    model_config = {'from_attributes': True}

class JournalLineCreate(BaseModel):
    account_code: str
    description: str = ''
    debit: Decimal = Field(default=Decimal('0'), ge=0)
    credit: Decimal = Field(default=Decimal('0'), ge=0)

class JournalCreate(BaseModel):
    period_id: int
    entry_date: date
    description: str = Field(min_length=2, max_length=500)
    reference_type: str|None = None
    reference_id: str|None = None
    lines: list[JournalLineCreate] = Field(min_length=2)

class JournalLineOut(JournalLineCreate):
    id: int; journal_id: int; line_no: int
    model_config = {'from_attributes': True}

class JournalOut(BaseModel):
    id: int; journal_no: str; period_id: int; entry_date: str; description: str; reference_type: str|None; reference_id: str|None; status: str; created_by: str; posted_by: str|None
    lines: list[JournalLineOut] = []
    model_config = {'from_attributes': True}

class LedgerRow(BaseModel):
    journal_no: str; entry_date: str; description: str; account_code: str; account_name: str; debit: Decimal; credit: Decimal

class TrialBalanceRow(BaseModel):
    account_code: str; account_name: str; debit: Decimal; credit: Decimal; balance: Decimal

class AccountingSummary(BaseModel):
    accounts: int; draft_journals: int; posted_journals: int; total_debit: Decimal; total_credit: Decimal; balanced: bool
