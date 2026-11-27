from fastapi import HTTPException
from sqlalchemy import func, select
from backend.app.models.master_data import Customer, Product
from backend.app.models.operations import SalesOrder, SalesOrderItem, StockMovement

class OperationsService:
    def __init__(self, db): self.db = db

    def create_order(self, payload, username):
        customer = self.db.get(Customer, payload.customer_id)
        if not customer: raise HTTPException(404, 'Customer not found')
        order = SalesOrder(order_no=f'SO-{self.db.query(SalesOrder).count()+1001:05d}', customer_id=customer.id, created_by=username)
        total = 0
        items = []
        for row in payload.items:
            product = self.db.get(Product, row.product_id)
            if not product: raise HTTPException(404, f'Product {row.product_id} not found')
            if product.stock < row.quantity: raise HTTPException(409, f'Insufficient stock for {product.name}')
            price = row.unit_price if row.unit_price is not None else product.price
            line_total = price * row.quantity
            total += line_total
            product.stock -= row.quantity
            items.append(SalesOrderItem(product_id=product.id, quantity=row.quantity, unit_price=price, line_total=line_total))
            self.db.add(StockMovement(movement_no=f'GI-{self.db.query(StockMovement).count()+5001:05d}', product_id=product.id, movement_type='issue', quantity=row.quantity, reference_type='sales_order', reference_id=order.order_no, note='خروج کالا بابت سفارش فروش', created_by=username))
        order.total = total
        self.db.add(order); self.db.flush()
        for item in items: item.order_id = order.id; self.db.add(item)
        self.db.commit(); self.db.refresh(order)
        order.items = items
        return order

    def stock_movement(self, payload, username):
        product = self.db.get(Product, payload.product_id)
        if not product: raise HTTPException(404, 'Product not found')
        if payload.movement_type == 'receipt': product.stock += payload.quantity
        elif payload.movement_type == 'issue':
            if product.stock < payload.quantity: raise HTTPException(409, 'Insufficient stock')
            product.stock -= payload.quantity
        else:
            # adjustment quantity is treated as an absolute target stock.
            product.stock = payload.quantity
        movement = StockMovement(movement_no=f'AD-{self.db.query(StockMovement).count()+7001:05d}', product_id=product.id, movement_type=payload.movement_type, quantity=payload.quantity, note=payload.note, created_by=username)
        self.db.add(movement); self.db.commit(); self.db.refresh(movement)
        return movement

    def movements(self, product_id=None):
        q = self.db.query(StockMovement).order_by(StockMovement.id.desc())
        if product_id: q = q.filter(StockMovement.product_id == product_id)
        return q.limit(100).all()

    def orders(self):
        return self.db.query(SalesOrder).order_by(SalesOrder.id.desc()).limit(100).all()

    def summary(self):
        return {
            'customers': self.db.query(Customer).count(),
            'products': self.db.query(Product).count(),
            'sales_orders': self.db.query(SalesOrder).count(),
            'stock_movements': self.db.query(StockMovement).count(),
            'low_stock_products': self.db.query(Product).filter(Product.stock <= Product.min_stock).count(),
        }
