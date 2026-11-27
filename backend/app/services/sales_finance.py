from decimal import Decimal
from fastapi import HTTPException
from backend.app.models.master_data import Customer
from backend.app.models.operations import SalesOrder
from backend.app.models.procurement_finance import JournalEntry
from backend.app.models.sales_finance import SalesInvoice, CustomerPayment

class SalesFinanceService:
    def __init__(self, db): self.db=db
    def summary(self):
        invoices=self.db.query(SalesInvoice).all()
        return {'sales_orders':self.db.query(SalesOrder).count(),'sales_invoices':len(invoices),'customer_payments':self.db.query(CustomerPayment).count(),'accounts_receivable':sum((i.total-i.paid for i in invoices),Decimal('0')),'cash_collected':sum((p.amount for p in self.db.query(CustomerPayment).all()),Decimal('0')),'journal_entries':self.db.query(JournalEntry).count()}
    def orders(self): return self.db.query(SalesOrder).order_by(SalesOrder.id.desc()).limit(100).all()
    def invoices(self): return self.db.query(SalesInvoice).order_by(SalesInvoice.id.desc()).limit(100).all()
    def payments(self): return self.db.query(CustomerPayment).order_by(CustomerPayment.id.desc()).limit(100).all()
    def create_invoice(self,payload,username):
        order=self.db.get(SalesOrder,payload.sales_order_id)
        if not order: raise HTTPException(404,'Sales order not found')
        if self.db.query(SalesInvoice).filter(SalesInvoice.sales_order_id==order.id).first(): raise HTTPException(409,'این سفارش قبلاً فاکتور شده است')
        if not self.db.get(Customer,order.customer_id): raise HTTPException(404,'Customer not found')
        inv=SalesInvoice(invoice_no=f'SINV-{self.db.query(SalesInvoice).count()+1001:05d}',sales_order_id=order.id,customer_id=order.customer_id,total=order.total,paid=0,created_by=username)
        self.db.add(inv); self.db.flush()
        self.db.add(JournalEntry(entry_no=f'JE-S-{self.db.query(JournalEntry).count()+1001:05d}',reference_type='sales_invoice',reference_id=inv.invoice_no,description='ثبت فاکتور فروش',debit=order.total,credit=order.total,account_debit='Accounts Receivable',account_credit='Sales Revenue',created_by=username))
        order.status='invoiced'; self.db.commit(); self.db.refresh(inv); return inv
    def pay(self,payload,username):
        inv=self.db.get(SalesInvoice,payload.invoice_id)
        if not inv: raise HTTPException(404,'Sales invoice not found')
        remaining=Decimal(inv.total)-Decimal(inv.paid)
        if payload.amount>remaining: raise HTTPException(409,'مبلغ پرداخت بیشتر از مانده فاکتور است')
        payment=CustomerPayment(payment_no=f'CP-{self.db.query(CustomerPayment).count()+1001:05d}',invoice_id=inv.id,amount=payload.amount,method=payload.method,reference=payload.reference,created_by=username)
        inv.paid=Decimal(inv.paid)+payload.amount
        inv.status='paid' if inv.paid>=inv.total else 'partial'
        self.db.add(payment); self.db.flush()
        self.db.add(JournalEntry(entry_no=f'JE-P-{self.db.query(JournalEntry).count()+1001:05d}',reference_type='customer_payment',reference_id=payment.payment_no,description='ثبت دریافت از مشتری',debit=payload.amount,credit=payload.amount,account_debit='Cash / Bank',account_credit='Accounts Receivable',created_by=username))
        self.db.commit(); self.db.refresh(payment); return payment
