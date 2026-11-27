from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.schemas.sales_finance import *
from backend.app.services.sales_finance import SalesFinanceService
from backend.app.services.audit import record
router=APIRouter(prefix='/api/v1/sales-finance',tags=['sales-finance'])
@router.get('/summary',response_model=SalesFinanceSummary)
def summary(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return SalesFinanceService(db).summary()
@router.get('/orders',response_model=list[SalesOrderOut])
def orders(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return SalesFinanceService(db).orders()
@router.get('/invoices',response_model=list[SalesInvoiceOut])
def invoices(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return SalesFinanceService(db).invoices()
@router.post('/invoices',response_model=SalesInvoiceOut)
def create_invoice(payload:SalesInvoiceCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=SalesFinanceService(db).create_invoice(payload,user.username); record(db,user.username,'sales_invoice','accounting',item.invoice_no); return item
@router.get('/payments',response_model=list[CustomerPaymentOut])
def payments(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return SalesFinanceService(db).payments()
@router.post('/payments',response_model=CustomerPaymentOut)
def pay(payload:CustomerPaymentCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=SalesFinanceService(db).pay(payload,user.username); record(db,user.username,'customer_payment','accounting',item.payment_no); return item
