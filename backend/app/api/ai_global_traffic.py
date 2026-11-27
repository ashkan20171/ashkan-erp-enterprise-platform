from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_global_traffic import AIGlobalRegion,AIGlobalTrafficPolicy,AIGlobalTrafficEvent
from app.services.ai_global_traffic import AIGlobalTraffic
router=APIRouter(prefix='/api/v1/ai-global-traffic',tags=['AI Global Traffic'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIGlobalTraffic.overview(db)
@router.get('/regions')
def regions(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIGlobalRegion).order_by(AIGlobalRegion.id.desc()).all()]
@router.post('/regions')
def register(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIGlobalTraffic.register_region(db,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/regions/{region_id}/probe')
def probe(region_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIGlobalTraffic.probe(db,region_id,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIGlobalTrafficPolicy).order_by(AIGlobalTrafficPolicy.id.desc()).all()]
@router.post('/policies')
def policy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIGlobalTraffic.policy(db,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/route')
def route(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIGlobalTraffic.route(db,payload.get('policy_id'))
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/failover/{region_id}')
def failover(region_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIGlobalTraffic.failover(db,region_id)
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/events')
def events(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIGlobalTrafficEvent).order_by(AIGlobalTrafficEvent.id.desc()).limit(200).all()]
