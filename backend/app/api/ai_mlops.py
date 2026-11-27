from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_mlops import AIModelVersion, AIModelDeployment, AIModelEvaluation
from app.services.ai_mlops import AIMLOpsService

router=APIRouter(prefix='/api/v1/ai-mlops', tags=['AI MLOps & Model Operations'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def vd(x): return {'id':x.id,'model_id':x.model_id,'version':x.version,'artifact_uri':x.artifact_uri,'status':x.status,'evaluation_score':x.evaluation_score,'created_by':x.created_by,'created_at':x.created_at}
def dd(x): return {'id':x.id,'model_id':x.model_id,'version_id':x.version_id,'environment':x.environment,'strategy':x.strategy,'traffic_percent':x.traffic_percent,'status':x.status,'deployed_at':x.deployed_at,'rollback_of':x.rollback_of}
def ed(x): return {'id':x.id,'model_id':x.model_id,'version_id':x.version_id,'accuracy':x.accuracy,'safety':x.safety,'latency_ms':x.latency_ms,'drift_score':x.drift_score,'overall_score':x.overall_score,'decision':x.decision,'metrics':x.metrics,'created_at':x.created_at}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIMLOpsService.overview(db)
@router.get('/versions')
def versions(db:Session=Depends(get_db)): return [vd(x) for x in db.query(AIModelVersion).order_by(AIModelVersion.id.desc()).limit(200).all()]
@router.post('/versions')
def create_version(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return vd(AIMLOpsService.register_version(db,payload,getattr(user,'username',None) or 'admin'))
@router.post('/versions/{version_id}/promote')
def promote(version_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIModelVersion,version_id)
    if not x: raise HTTPException(404,'Version not found')
    try: return vd(AIMLOpsService.promote(db,x,payload.get('target','candidate')))
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/deployments')
def deployments(db:Session=Depends(get_db)): return [dd(x) for x in db.query(AIModelDeployment).order_by(AIModelDeployment.id.desc()).limit(200).all()]
@router.post('/deployments')
def deploy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return dd(AIMLOpsService.deploy(db,payload))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/deployments/{deployment_id}/rollback')
def rollback(deployment_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIModelDeployment,deployment_id)
    if not x: raise HTTPException(404,'Deployment not found')
    return dd(AIMLOpsService.rollback(db,x))
@router.get('/evaluations')
def evaluations(db:Session=Depends(get_db)): return [ed(x) for x in db.query(AIModelEvaluation).order_by(AIModelEvaluation.id.desc()).limit(200).all()]
@router.post('/evaluations')
def evaluate(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ed(AIMLOpsService.evaluate(db,payload))
    except (ValueError,TypeError) as e: raise HTTPException(400,str(e))
