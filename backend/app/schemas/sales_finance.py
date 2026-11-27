from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class SalesInvoiceCreate(BaseModel):
    sales_order_id: int
class SalesInvoiceOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; invoice_no:str; sales_order_id:int; customer_id:int; total:Decimal; paid:Decimal; status:str; created_by:str; created_at:datetime
class CustomerPaymentCreate(BaseModel):
    invoice_id:int; amount:Decimal=Field(gt=0); method:str='bank'; reference:str|None=None
class CustomerPaymentOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; payment_no:str; invoice_id:int; amount:Decimal; method:str; reference:str|None; created_by:str; created_at:datetime
class SalesFinanceSummary(BaseModel):
    sales_orders:int; sales_invoices:int; customer_payments:int; accounts_receivable:Decimal; cash_collected:Decimal; journal_entries:int
class SalesOrderOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; order_no:str; customer_id:int; status:str; total:Decimal; created_by:str; created_at:datetime
