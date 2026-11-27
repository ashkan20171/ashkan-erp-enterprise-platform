from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_risk import AIModelRegistry, AIRiskFinding, AIEvaluationRun
from app.services.ai_risk import AIRiskService

router=APIRouter(prefix='/api/v1/ai-risk',tags=['AI Risk & Compliance'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')

@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIRiskService.overview(db)
@router.post('/scan')
def scan(db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return AIRiskService.scan(db)
@router.get('/models')
def models(db:Session=Depends(get_db)):
    return [{'id':m.id,'name':m.name,'provider':m.provider,'model_name':m.model_name,'environment':m.environment,'data_classification':m.data_classification,'enabled':m.enabled,'risk_score':m.risk_score} for m in db.query(AIModelRegistry).order_by(AIModelRegistry.id.desc()).all()]
@router.post('/models')
def create_model(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    m=AIRiskService.register_model(db,payload); return {'id':m.id,'status':'created'}
@router.get('/findings')
def findings(db:Session=Depends(get_db)):
    return [{'id':f.id,'title':f.title,'category':f.category,'severity':f.severity,'status':f.status,'score':f.score,'details':f.details,'created_at':f.created_at} for f in db.query(AIRiskFinding).order_by(AIRiskFinding.id.desc()).limit(100).all()]
@router.post('/findings/{finding_id}/resolve')
def resolve(finding_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    f=db.get(AIRiskFinding,finding_id)
    if not f: raise HTTPException(404,'Finding not found')
    f.status='resolved'; db.commit(); return {'id':f.id,'status':f.status}
@router.get('/evaluations')
def evaluations(db:Session=Depends(get_db)):
    return [{'id':e.id,'model_id':e.model_id,'accuracy_score':e.accuracy_score,'safety_score':e.safety_score,'explainability_score':e.explainability_score,'drift_score':e.drift_score,'result':e.result,'created_at':e.created_at} for e in db.query(AIEvaluationRun).order_by(AIEvaluationRun.id.desc()).limit(100).all()]
@router.post('/evaluations')
def evaluate(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    e=AIRiskService.evaluate(db,payload); return {'id':e.id,'status':e.result.get('status'),'overall_score':e.result.get('overall_score')}
