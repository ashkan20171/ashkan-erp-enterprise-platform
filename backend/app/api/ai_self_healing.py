from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_self_healing import AISelfHealingPolicy, AISelfHealingIncident
from app.services.ai_self_healing import AISelfHealing
router=APIRouter(prefix='/api/v1/ai-self-healing',tags=['AI Global Self-Healing'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AISelfHealing.overview(db)
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AISelfHealingPolicy).order_by(AISelfHealingPolicy.id.desc()).all()]
@router.post('/policies')
def create(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return ser(AISelfHealing.create_policy(db,payload))
@router.post('/scan')
def scan(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return AISelfHealing.scan(db,payload.get('policy_id'))
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/incidents')
def incidents(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AISelfHealingIncident).order_by(AISelfHealingIncident.id.desc()).limit(200).all()]
@router.post('/incidents/{incident_id}/failover')
def failover(incident_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ser(AISelfHealing.failover(db,incident_id,bool(payload.get('approve',False))))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/incidents/{incident_id}/recover')
def recover(incident_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try:
        from backend.app.models.ai_global_traffic import AIGlobalRegion
        inc=db.get(AISelfHealingIncident,incident_id)
        if not inc: raise ValueError('Incident not found')
        region=db.get(AIGlobalRegion,inc.region_id)
        if not region: raise ValueError('Region not found')
        if payload.get('health')!='healthy': raise ValueError('Recovery health must be explicitly confirmed as healthy')
        region.health='healthy'
        if 'error_rate' in payload: region.error_rate=max(0,float(payload['error_rate']))
        if 'latency_ms' in payload: region.latency_ms=max(0,float(payload['latency_ms']))
        db.commit()
        return ser(AISelfHealing.recover(db,incident_id))
    except ValueError as e: db.rollback(); raise HTTPException(400,str(e))
