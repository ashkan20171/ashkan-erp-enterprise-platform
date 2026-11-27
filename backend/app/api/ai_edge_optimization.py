from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_edge_optimization import AIEdgeOptimizationPolicy,AIEdgeTrafficForecast,AIEdgeOptimizationDecision
from app.services.ai_edge_optimization import AIEdgeOptimization
router=APIRouter(prefix='/api/v1/ai-edge-optimization',tags=['AI Edge Optimization'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIEdgeOptimization.overview(db)
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeOptimizationPolicy).order_by(AIEdgeOptimizationPolicy.id.desc()).all()]
@router.post('/policies')
def create_policy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return ser(AIEdgeOptimization.create_policy(db,payload))
@router.post('/forecast')
def forecast(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return [ser(x) for x in AIEdgeOptimization.forecast(db,payload.get('horizon_minutes',30))]
@router.post('/optimize')
def optimize(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return AIEdgeOptimization.optimize(db,payload.get('policy_id'),bool(payload.get('apply',False)))
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/forecasts')
def forecasts(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeTrafficForecast).order_by(AIEdgeTrafficForecast.id.desc()).limit(200).all()]
@router.get('/decisions')
def decisions(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIEdgeOptimizationDecision).order_by(AIEdgeOptimizationDecision.id.desc()).limit(200).all()]
