from decimal import Decimal
from fastapi import HTTPException
from backend.app.models.master_data import Product
from backend.app.models.procurement_finance import Supplier, PurchaseOrder, PurchaseOrderItem, GoodsReceipt, PurchaseInvoice, SupplierPayment, JournalEntry
from backend.app.models.operations import StockMovement

class ProcurementFinanceService:
    def __init__(self, db): self.db=db
    def create_order(self,payload,username):
        supplier=self.db.get(Supplier,payload.supplier_id)
        if not supplier: raise HTTPException(404,'Supplier not found')
        order=PurchaseOrder(order_no=f'PO-{self.db.query(PurchaseOrder).count()+2001:05d}',supplier_id=supplier.id,created_by=username)
        total=Decimal('0'); items=[]
        for row in payload.items:
            product=self.db.get(Product,row.product_id)
            if not product: raise HTTPException(404,f'Product {row.product_id} not found')
            price=row.unit_price if row.unit_price is not None else product.price
            line=price*row.quantity; total+=line
            items.append(PurchaseOrderItem(product_id=product.id,quantity=row.quantity,unit_price=price,line_total=line))
        order.total=total; self.db.add(order); self.db.flush()
        for item in items: item.order_id=order.id; self.db.add(item)
        self.db.commit(); self.db.refresh(order); order.items=items
        return order
    def receive(self,payload,username):
        order=self.db.get(PurchaseOrder,payload.purchase_order_id)
        product=self.db.get(Product,payload.product_id)
        if not order or not product: raise HTTPException(404,'Purchase order or product not found')
        valid=any(i.product_id==product.id and i.quantity>=payload.quantity for i in self.db.query(PurchaseOrderItem).filter(PurchaseOrderItem.order_id==order.id).all())
        if not valid: raise HTTPException(400,'Receipt exceeds ordered quantity or product is not in order')
        product.stock += payload.quantity
        receipt=GoodsReceipt(receipt_no=f'GR-{self.db.query(GoodsReceipt).count()+3001:05d}',purchase_order_id=order.id,product_id=product.id,quantity=payload.quantity,created_by=username)
        self.db.add(receipt)
        self.db.add(StockMovement(movement_no=f'GR-{self.db.query(StockMovement).count()+9001:05d}',product_id=product.id,movement_type='receipt',quantity=payload.quantity,reference_type='purchase_order',reference_id=order.order_no,note='دریافت کالا بابت سفارش خرید',created_by=username))
        order.status='received'
        self.db.commit(); self.db.refresh(receipt); return receipt
    def create_invoice(self,payload,username):
        order=self.db.get(PurchaseOrder,payload.purchase_order_id)
        if not order: raise HTTPException(404,'Purchase order not found')
        existing=self.db.query(PurchaseInvoice).filter(PurchaseInvoice.purchase_order_id==order.id).first()
        if existing: raise HTTPException(409,'Invoice already exists')
        inv=PurchaseInvoice(invoice_no=f'PI-{self.db.query(PurchaseInvoice).count()+8001:05d}',purchase_order_id=order.id,supplier_id=order.supplier_id,total=order.total,created_by=username)
        self.db.add(inv); self.db.flush()
        self.db.add(JournalEntry(entry_no=f'JE-{self.db.query(JournalEntry).count()+10001:05d}',reference_type='purchase_invoice',reference_id=inv.invoice_no,description=f'ثبت فاکتور خرید {inv.invoice_no}',debit=order.total,credit=order.total,account_debit='Inventory / Expense',account_credit='Accounts Payable',created_by=username))
        self.db.commit(); self.db.refresh(inv); return inv
    def pay(self,payload,username):
        inv=self.db.get(PurchaseInvoice,payload.invoice_id)
        if not inv: raise HTTPException(404,'Purchase invoice not found')
        outstanding=Decimal(inv.total)-Decimal(inv.paid)
        if payload.amount>outstanding: raise HTTPException(409,'Payment exceeds outstanding balance')
        inv.paid=Decimal(inv.paid)+payload.amount
        inv.status='paid' if inv.paid>=inv.total else 'partially-paid'
        payment=SupplierPayment(payment_no=f'PAY-{self.db.query(SupplierPayment).count()+4501:05d}',invoice_id=inv.id,amount=payload.amount,method=payload.method,reference=payload.reference,created_by=username)
        self.db.add(payment); self.db.add(JournalEntry(entry_no=f'JE-{self.db.query(JournalEntry).count()+10001:05d}',reference_type='supplier_payment',reference_id=payment.payment_no,description=f'پرداخت فاکتور {inv.invoice_no}',debit=payload.amount,credit=payload.amount,account_debit='Accounts Payable',account_credit='Cash / Bank',created_by=username))
        self.db.commit(); self.db.refresh(payment); return payment
    def orders(self): return self.db.query(PurchaseOrder).order_by(PurchaseOrder.id.desc()).limit(100).all()
    def invoices(self): return self.db.query(PurchaseInvoice).order_by(PurchaseInvoice.id.desc()).limit(100).all()
    def payments(self): return self.db.query(SupplierPayment).order_by(SupplierPayment.id.desc()).limit(100).all()
    def journal(self): return self.db.query(JournalEntry).order_by(JournalEntry.id.desc()).limit(100).all()
    def summary(self):
        invoices=self.db.query(PurchaseInvoice).all()
        return {'purchase_orders':self.db.query(PurchaseOrder).count(),'goods_receipts':self.db.query(GoodsReceipt).count(),'purchase_invoices':self.db.query(PurchaseInvoice).count(),'supplier_payments':self.db.query(SupplierPayment).count(),'accounts_payable':sum((Decimal(i.total)-Decimal(i.paid) for i in invoices),Decimal('0')),'inventory_receipts':self.db.query(GoodsReceipt).count(),'journal_entries':self.db.query(JournalEntry).count()}
