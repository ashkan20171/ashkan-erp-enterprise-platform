from fastapi import HTTPException
from backend.app.models.master_data import Customer, Product
from backend.app.repositories.master_data import CustomerRepository, ProductRepository
class MasterDataService:
    def __init__(self,db): self.db=db; self.customers=CustomerRepository(db); self.products=ProductRepository(db)
    def create_customer(self,payload):
        if self.customers.by_code(payload.code): raise HTTPException(409,'Customer code already exists')
        item=Customer(**payload.model_dump()); self.db.add(item); self.db.commit(); self.db.refresh(item); return item
    def update_customer(self,item_id,payload):
        item=self.customers.get(item_id)
        if not item: raise HTTPException(404,'Customer not found')
        for k,v in payload.model_dump().items(): setattr(item,k,v)
        self.db.commit(); self.db.refresh(item); return item
    def delete_customer(self,item_id):
        item=self.customers.get(item_id)
        if not item: raise HTTPException(404,'Customer not found')
        self.db.delete(item); self.db.commit()
    def create_product(self,payload):
        if self.products.by_sku(payload.sku): raise HTTPException(409,'SKU already exists')
        item=Product(**payload.model_dump()); self.db.add(item); self.db.commit(); self.db.refresh(item); return item
    def update_product(self,item_id,payload):
        item=self.products.get(item_id)
        if not item: raise HTTPException(404,'Product not found')
        for k,v in payload.model_dump().items(): setattr(item,k,v)
        self.db.commit(); self.db.refresh(item); return item
    def delete_product(self,item_id):
        item=self.products.get(item_id)
        if not item: raise HTTPException(404,'Product not found')
        self.db.delete(item); self.db.commit()
