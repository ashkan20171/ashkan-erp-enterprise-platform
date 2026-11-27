from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_edge_gateway import AIEdgeGatewayPolicy,AIEdgeGatewayDecision,AIEdgeGatewayEvent
from app.services.ai_edge_gateway import AIEdgeGateway
router=APIRouter(prefix='/api/v1/ai-edge-gateway',tags=['AI Edge Gateway'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIEdgeGateway.overview(db)
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeGatewayPolicy).order_by(AIEdgeGatewayPolicy.id.desc()).all()]
@router.post('/policies')
def create_policy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return ser(AIEdgeGateway.create_policy(db,payload))
@router.post('/dns/resolve')
def resolve(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIEdgeGateway.resolve(db,payload)
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/failover/{region_id}')
def failover(region_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIEdgeGateway.failover(db,region_id)
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/decisions')
def decisions(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeGatewayDecision).order_by(AIEdgeGatewayDecision.id.desc()).limit(200).all()]
@router.get('/events')
def events(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeGatewayEvent).order_by(AIEdgeGatewayEvent.id.desc()).limit(200).all()]
