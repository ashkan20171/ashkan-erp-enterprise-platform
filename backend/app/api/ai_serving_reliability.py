from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_serving_reliability import AIServingReliabilityPolicy, AIServingSLO, AIServingIncident, AIServingFailover
from app.services.ai_serving_reliability import AIServingReliability
router=APIRouter(prefix='/api/v1/ai-serving',tags=['AI Serving Reliability'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/reliability/overview')
def overview(db:Session=Depends(get_db)): return AIServingReliability.overview(db)
@router.get('/reliability/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIServingReliabilityPolicy).order_by(AIServingReliabilityPolicy.id.desc()).all()]
@router.post('/reliability/endpoints/{endpoint_id}/policy')
def policy(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIServingReliability.policy(db,endpoint_id,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/reliability/endpoints/{endpoint_id}/autoscale')
def autoscale(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return AIServingReliability.autoscale(db,endpoint_id,payload)
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/reliability/slos')
def slos(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIServingSLO).order_by(AIServingSLO.id.desc()).all()]
@router.post('/reliability/endpoints/{endpoint_id}/slo')
def slo(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIServingReliability.slo(db,endpoint_id,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/reliability/incidents')
def incidents(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIServingIncident).order_by(AIServingIncident.id.desc()).limit(200).all()]
@router.post('/reliability/endpoints/{endpoint_id}/incidents')
def incident(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIServingReliability.incident(db,endpoint_id,payload))
    except ValueError as e:raise HTTPException(400,str(e))
@router.post('/reliability/incidents/{incident_id}/resolve')
def resolve(incident_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIServingReliability.resolve_incident(db,incident_id))
    except ValueError as e:raise HTTPException(400,str(e))
@router.get('/reliability/circuits')
def circuits(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIServingFailover).order_by(AIServingFailover.id.desc()).all()]
@router.post('/reliability/endpoints/{endpoint_id}/circuit')
def circuit(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:return ser(AIServingReliability.circuit(db,endpoint_id,payload))
    except ValueError as e:raise HTTPException(400,str(e))
