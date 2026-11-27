from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_governance import AIGovernancePolicy, AIDecisionReview
from app.services.ai_governance import AIGovernance

router = APIRouter(prefix='/api/v1/ai-governance', tags=['AI Governance'])

def is_admin(u):
    return getattr(u, 'role', None) == 'admin' or (isinstance(u, dict) and u.get('role') == 'admin')

@router.get('/overview')
def overview(db: Session = Depends(get_db)): return AIGovernance.overview(db)

@router.get('/policies')
def policies(db: Session = Depends(get_db)):
    return [{'id':p.id,'name':p.name,'action_type':p.action_type,'max_risk_score':p.max_risk_score,'min_confidence':p.min_confidence,'explainability_required':p.explainability_required,'human_approval_required':p.human_approval_required,'enabled':p.enabled} for p in AIGovernance.policies(db)]

@router.post('/policies')
def create_policy(payload: dict, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if not is_admin(user): raise HTTPException(403, 'Admin permission required')
    p=AIGovernancePolicy(name=payload.get('name','AI Governance Policy'),action_type=payload.get('action_type','*'),max_risk_score=float(payload.get('max_risk_score',40)),min_confidence=float(payload.get('min_confidence',70)),explainability_required=bool(payload.get('explainability_required',True)),human_approval_required=bool(payload.get('human_approval_required',True)),enabled=bool(payload.get('enabled',True)))
    db.add(p); db.commit(); db.refresh(p); return {'id':p.id,'status':'created'}

@router.post('/policies/{policy_id}/toggle')
def toggle_policy(policy_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    if not is_admin(user): raise HTTPException(403,'Admin permission required')
    p=db.get(AIGovernancePolicy,policy_id)
    if not p: raise HTTPException(404,'Policy not found')
    p.enabled=not p.enabled; db.commit(); return {'id':p.id,'enabled':p.enabled}

@router.post('/explain')
def explain(payload:dict, db:Session=Depends(get_db)): return AIGovernance.explain(db,payload.get('action_type','monitor'),payload.get('risk_score'),payload.get('confidence'))

@router.get('/reviews')
def reviews(db:Session=Depends(get_db)):
    return [{'id':r.id,'action_type':r.action_type,'decision':r.decision,'risk_score':r.risk_score,'confidence':r.confidence,'explanation':r.explanation,'feedback':r.feedback,'reviewer':r.reviewer,'created_at':r.created_at} for r in db.query(AIDecisionReview).order_by(AIDecisionReview.id.desc()).limit(100).all()]

@router.post('/reviews')
def review(payload:dict, db:Session=Depends(get_db), user=Depends(get_current_user)):
    username = getattr(user,'username',None) or (user.get('username') if isinstance(user,dict) else None)
    item=AIGovernance.record_review(db,payload,username)
    return {'id':item.id,'status':'recorded'}
