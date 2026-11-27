from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class PurchaseOrderItemCreate(BaseModel):
    product_id:int
    quantity:int=Field(gt=0)
    unit_price:Decimal|None=Field(default=None, ge=0)
class PurchaseOrderCreate(BaseModel):
    supplier_id:int
    items:list[PurchaseOrderItemCreate]=Field(min_length=1)
class PurchaseOrderItemOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; product_id:int; quantity:int; unit_price:Decimal; line_total:Decimal
class PurchaseOrderOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; order_no:str; supplier_id:int; status:str; total:Decimal; created_by:str; created_at:datetime; items:list[PurchaseOrderItemOut]=[]
class GoodsReceiptCreate(BaseModel):
    purchase_order_id:int
    product_id:int
    quantity:int=Field(gt=0)
class GoodsReceiptOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; receipt_no:str; purchase_order_id:int; product_id:int; quantity:int; created_by:str; created_at:datetime
class PurchaseInvoiceCreate(BaseModel):
    purchase_order_id:int
class PurchaseInvoiceOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; invoice_no:str; purchase_order_id:int; supplier_id:int; total:Decimal; paid:Decimal; status:str; created_by:str; created_at:datetime
class SupplierPaymentCreate(BaseModel):
    invoice_id:int
    amount:Decimal=Field(gt=0)
    method:str='bank'
    reference:str|None=None
class SupplierPaymentOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; payment_no:str; invoice_id:int; amount:Decimal; method:str; reference:str|None; created_by:str; created_at:datetime
class JournalEntryOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; entry_no:str; reference_type:str; reference_id:str; description:str; debit:Decimal; credit:Decimal; account_debit:str; account_credit:str; created_by:str; created_at:datetime
class FinanceSummary(BaseModel):
    purchase_orders:int; goods_receipts:int; purchase_invoices:int; supplier_payments:int; accounts_payable:Decimal; inventory_receipts:int; journal_entries:int
