from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.core.security import get_current_user, require_admin
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.services.event_bus import enqueue, snapshot, event_bus

router=APIRouter(prefix='/api/v1/event-bus', tags=['event-bus'])

class EventCreate(BaseModel):
    event_type: str = Field(min_length=3, max_length=160)
    aggregate_type: str = Field(min_length=1, max_length=100)
    aggregate_id: str = Field(min_length=1, max_length=100)
    payload: dict = Field(default_factory=dict)

@router.get('/overview')
def overview(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    data=snapshot(db); data['redis_configured']=event_bus.client is not None; data['checked_at']=datetime.now(timezone.utc).isoformat(); return data

@router.get('/outbox')
def outbox(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    from backend.app.models.event_bus import OutboxEvent
    rows=db.query(OutboxEvent).order_by(OutboxEvent.id.desc()).limit(50).all()
    return [{'id':r.id,'event_id':r.event_id,'event_type':r.event_type,'aggregate_type':r.aggregate_type,'aggregate_id':r.aggregate_id,'status':r.status,'attempts':r.attempts,'created_at':r.created_at.isoformat(),'published_at':r.published_at.isoformat() if r.published_at else None,'last_error':r.last_error} for r in rows]

@router.post('/publish', dependencies=[Depends(require_admin)])
def publish(payload: EventCreate, db: Session=Depends(get_db)):
    return enqueue(db,payload.event_type,payload.aggregate_type,payload.aggregate_id,payload.payload).__dict__ | {'created_at': datetime.now(timezone.utc).isoformat()}

@router.post('/dispatch', dependencies=[Depends(require_admin)])
async def dispatch():
    from backend.app.services.event_bus import dispatch_outbox_once
    if event_bus.client is None: raise HTTPException(503,'Redis is not available')
    count=await dispatch_outbox_once(); return {'published':count}
