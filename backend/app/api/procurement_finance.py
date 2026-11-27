from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.schemas.procurement_finance import *
from backend.app.services.procurement_finance import ProcurementFinanceService
from backend.app.services.audit import record
router=APIRouter(prefix='/api/v1/procurement-finance',tags=['procurement-finance'])
@router.get('/summary',response_model=FinanceSummary)
def summary(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return ProcurementFinanceService(db).summary()
@router.get('/orders',response_model=list[PurchaseOrderOut])
def orders(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return ProcurementFinanceService(db).orders()
@router.post('/orders',response_model=PurchaseOrderOut)
def create_order(payload:PurchaseOrderCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=ProcurementFinanceService(db).create_order(payload,user.username); record(db,user.username,'create_purchase_order','purchasing',item.order_no); return item
@router.post('/receipts',response_model=GoodsReceiptOut)
def receive(payload:GoodsReceiptCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=ProcurementFinanceService(db).receive(payload,user.username); record(db,user.username,'goods_receipt','inventory',item.receipt_no); return item
@router.get('/invoices',response_model=list[PurchaseInvoiceOut])
def invoices(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return ProcurementFinanceService(db).invoices()
@router.post('/invoices',response_model=PurchaseInvoiceOut)
def invoice(payload:PurchaseInvoiceCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=ProcurementFinanceService(db).create_invoice(payload,user.username); record(db,user.username,'purchase_invoice','accounting',item.invoice_no); return item
@router.get('/payments',response_model=list[SupplierPaymentOut])
def payments(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return ProcurementFinanceService(db).payments()
@router.post('/payments',response_model=SupplierPaymentOut)
def pay(payload:SupplierPaymentCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=ProcurementFinanceService(db).pay(payload,user.username); record(db,user.username,'supplier_payment','accounting',item.payment_no); return item
@router.get('/journal',response_model=list[JournalEntryOut])
def journal(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return ProcurementFinanceService(db).journal()
