from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_autonomy import AIAutonomyPolicy, AIAutonomyAction
from app.services.ai_autonomy import AIAutonomy

router = APIRouter(prefix='/api/v1/ai-autonomy', tags=['AI Autonomous Operations'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')

@router.get('/overview')
def overview(db: Session=Depends(get_db)): return AIAutonomy.overview(db)
@router.get('/policies')
def policies(db: Session=Depends(get_db)): return AIAutonomy.policies(db)
@router.get('/actions')
def actions(db: Session=Depends(get_db)):
    return [{'id':a.id,'decision_id':a.decision_id,'action_type':a.action_type,'status':a.status,'risk_score':a.risk_score,'confidence':a.confidence,'guardrail_result':a.guardrail_result,'created_at':a.created_at} for a in db.query(AIAutonomyAction).order_by(AIAutonomyAction.id.desc()).limit(100).all()]
@router.post('/simulate')
def simulate(payload: dict, db: Session=Depends(get_db)): return AIAutonomy.simulate(db,payload)
@router.post('/policies')
def create_policy(payload: dict, db: Session=Depends(get_db), user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    p=AIAutonomyPolicy(name=payload.get('name','AI Autonomy Policy'),action_type=payload.get('action_type','*'),max_risk_score=float(payload.get('max_risk_score',30)),min_confidence=float(payload.get('min_confidence',75)),require_human=bool(payload.get('require_human',True)),enabled=bool(payload.get('enabled',True)))
    db.add(p); db.commit(); db.refresh(p); return {'id':p.id,'status':'created'}
@router.post('/policies/{policy_id}/toggle')
def toggle(policy_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    p=db.get(AIAutonomyPolicy,policy_id)
    if not p: raise HTTPException(404,'Policy not found')
    p.enabled=not p.enabled; db.commit(); return {'id':p.id,'enabled':p.enabled}
