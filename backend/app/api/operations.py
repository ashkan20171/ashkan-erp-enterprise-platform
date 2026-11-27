from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.schemas.operations import SalesOrderCreate, SalesOrderOut, StockMovementCreate, StockMovementOut, OperationsSummary
from backend.app.services.operations import OperationsService
from backend.app.services.audit import record

router = APIRouter(prefix='/api/v1/operations', tags=['operations'])

@router.get('/summary', response_model=OperationsSummary)
def summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return OperationsService(db).summary()

@router.get('/orders', response_model=list[SalesOrderOut])
def orders(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return OperationsService(db).orders()

@router.post('/orders', response_model=SalesOrderOut)
def create_order(payload: SalesOrderCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = OperationsService(db).create_order(payload, user.username)
    record(db, user.username, 'create_sales_order', 'sales', f'Created {item.order_no}')
    from backend.app.services.event_bus import enqueue
    enqueue(db, 'sales.order.created', 'sales_order', item.id, {'order_no': item.order_no, 'customer_id': item.customer_id, 'total': str(item.total), 'created_by': user.username})
    return item

@router.get('/stock-movements', response_model=list[StockMovementOut])
def movements(product_id: int | None = None, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return OperationsService(db).movements(product_id)

@router.post('/stock-movements', response_model=StockMovementOut)
def create_movement(payload: StockMovementCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = OperationsService(db).stock_movement(payload, user.username)
    record(db, user.username, 'stock_movement', 'inventory', f'{item.movement_no} / {item.movement_type}')
    from backend.app.services.event_bus import enqueue
    enqueue(db, 'inventory.stock.movement.created', 'stock_movement', item.id, {'movement_no': item.movement_no, 'product_id': item.product_id, 'movement_type': item.movement_type, 'quantity': item.quantity, 'created_by': user.username})
    return item
