from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_operations import AIDecision, AIGuardrail
from app.services.ai_operations import AIOperations
router=APIRouter(prefix='/api/v1/ai-operations',tags=['AI Operations'])
def admin(u): return getattr(u,'role',None)== 'admin' or (isinstance(u,dict) and u.get('role')=='admin')
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIOperations.analyze(db)
@router.post('/decisions')
def decide(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return AIOperations.decide(db,payload)
@router.get('/decisions')
def decisions(db:Session=Depends(get_db)):
    return [{'id':x.id,'decision_type':x.decision_type,'recommendation':x.recommendation,'action':x.action,'confidence':x.confidence,'risk_score':x.risk_score,'human_required':x.human_required,'status':x.status,'created_at':x.created_at} for x in db.query(AIDecision).order_by(AIDecision.id.desc()).limit(100).all()]
@router.post('/simulate')
def simulate(payload:dict,db:Session=Depends(get_db)): return AIOperations.simulate(db,payload)
@router.get('/guardrails')
def guardrails(db:Session=Depends(get_db)):
    return [{'id':g.id,'name':g.name,'action_type':g.action_type,'max_risk_score':g.max_risk_score,'requires_human':g.requires_human,'enabled':g.enabled} for g in db.query(AIGuardrail).order_by(AIGuardrail.id).all()]
