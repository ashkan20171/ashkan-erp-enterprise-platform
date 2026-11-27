from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from backend.app.models.master_data import Customer, Product
class CustomerRepository:
    def __init__(self, db: Session): self.db = db
    def list(self, q=''):
        stmt=select(Customer).order_by(Customer.id.desc())
        if q: stmt=stmt.where(or_(Customer.code.ilike(f'%{q}%'),Customer.name.ilike(f'%{q}%'),Customer.phone.ilike(f'%{q}%')))
        return list(self.db.scalars(stmt))
    def get(self,item_id): return self.db.get(Customer,item_id)
    def by_code(self,code): return self.db.query(Customer).filter(Customer.code==code).first()
class ProductRepository:
    def __init__(self, db: Session): self.db=db
    def list(self,q=''):
        stmt=select(Product).order_by(Product.id.desc())
        if q: stmt=stmt.where(or_(Product.sku.ilike(f'%{q}%'),Product.name.ilike(f'%{q}%'),Product.category.ilike(f'%{q}%')))
        return list(self.db.scalars(stmt))
    def get(self,item_id): return self.db.get(Product,item_id)
    def by_sku(self,sku): return self.db.query(Product).filter(Product.sku==sku).first()
