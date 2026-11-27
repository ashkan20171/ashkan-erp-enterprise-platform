from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_global_load_balancing import AIGlobalLBPolicy,AIGlobalRoutingDecision
from app.services.ai_global_load_balancing import AIGlobalLoadBalancing
router=APIRouter(prefix='/api/v1/ai-global-lb',tags=['AI Global Load Balancing'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIGlobalLoadBalancing.overview(db)
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIGlobalLBPolicy).order_by(AIGlobalLBPolicy.id.desc()).all()]
@router.post('/policies')
def create_policy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return ser(AIGlobalLoadBalancing.create_policy(db,payload))
@router.post('/route')
def route(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIGlobalLoadBalancing.route(db,payload)
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/failback/{region_id}')
def failback(region_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIGlobalLoadBalancing.failback(db,region_id)
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/decisions')
def decisions(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIGlobalRoutingDecision).order_by(AIGlobalRoutingDecision.id.desc()).limit(200).all()]
