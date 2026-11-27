from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.schemas.master_data import CustomerCreate, CustomerOut, CustomerUpdate, ProductCreate, ProductOut, ProductUpdate
from backend.app.services.master_data import MasterDataService
from backend.app.services.audit import record

router = APIRouter(prefix='/api/v1/master-data', tags=['master-data'])

@router.get('/customers', response_model=list[CustomerOut])
def customers(q: str = '', db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return MasterDataService(db).customers.list(q)

@router.post('/customers', response_model=CustomerOut)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = MasterDataService(db).create_customer(payload); record(db,user.username,'create_customer','crm',f'Created {item.code}'); return item

@router.put('/customers/{item_id}', response_model=CustomerOut)
def update_customer(item_id:int,payload:CustomerUpdate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=MasterDataService(db).update_customer(item_id,payload); record(db,user.username,'update_customer','crm',f'Updated {item.code}'); return item

@router.delete('/customers/{item_id}')
def delete_customer(item_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    MasterDataService(db).delete_customer(item_id); record(db,user.username,'delete_customer','crm',f'Deleted customer {item_id}'); return {'ok':True}

@router.get('/products', response_model=list[ProductOut])
def products(q: str = '', db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return MasterDataService(db).products.list(q)

@router.post('/products', response_model=ProductOut)
def create_product(payload:ProductCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=MasterDataService(db).create_product(payload); record(db,user.username,'create_product','inventory',f'Created {item.sku}'); return item

@router.put('/products/{item_id}', response_model=ProductOut)
def update_product(item_id:int,payload:ProductUpdate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=MasterDataService(db).update_product(item_id,payload); record(db,user.username,'update_product','inventory',f'Updated {item.sku}'); return item

@router.delete('/products/{item_id}')
def delete_product(item_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    MasterDataService(db).delete_product(item_id); record(db,user.username,'delete_product','inventory',f'Deleted product {item_id}'); return {'ok':True}
