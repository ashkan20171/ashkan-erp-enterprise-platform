from sqlalchemy.orm import Session
from backend.app.repositories.master_data import CustomerRepository, ProductRepository
class UnitOfWork:
    def __init__(self, db: Session):
        self.db=db; self.customers=CustomerRepository(db); self.products=ProductRepository(db)
    def commit(self): self.db.commit()
    def rollback(self): self.db.rollback()
