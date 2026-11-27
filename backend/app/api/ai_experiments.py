from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_experiments import AIExperiment, AIExperimentRun
from app.services.ai_experiments import AIExperimentService

router=APIRouter(prefix='/api/v1/ai-experiments',tags=['AI Experiments & Model Serving'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def xd(x): return {'id':x.id,'name':x.name,'model_id':x.model_id,'champion_version_id':x.champion_version_id,'challenger_version_id':x.challenger_version_id,'status':x.status,'traffic_percent':x.traffic_percent,'auto_rollback':x.auto_rollback,'created_at':x.created_at}
def rd(x): return {'id':x.id,'experiment_id':x.experiment_id,'champion_score':x.champion_score,'challenger_score':x.challenger_score,'champion_latency_ms':x.champion_latency_ms,'challenger_latency_ms':x.challenger_latency_ms,'decision':x.decision,'metrics':x.metrics,'created_at':x.created_at}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIExperimentService.overview(db)
@router.get('/experiments')
def experiments(db:Session=Depends(get_db)): return [xd(x) for x in db.query(AIExperiment).order_by(AIExperiment.id.desc()).limit(200).all()]
@router.post('/experiments')
def create(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return xd(AIExperimentService.create(db,payload))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/experiments/{experiment_id}/start')
def start(experiment_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIExperiment,experiment_id)
    if not x: raise HTTPException(404,'Experiment not found')
    try: return xd(AIExperimentService.start(db,x))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/experiments/{experiment_id}/stop')
def stop(experiment_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIExperiment,experiment_id)
    if not x: raise HTTPException(404,'Experiment not found')
    return xd(AIExperimentService.stop(db,x))
@router.get('/runs')
def runs(db:Session=Depends(get_db)): return [rd(x) for x in db.query(AIExperimentRun).order_by(AIExperimentRun.id.desc()).limit(200).all()]
@router.post('/experiments/{experiment_id}/run')
def run(experiment_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIExperiment,experiment_id)
    if not x: raise HTTPException(404,'Experiment not found')
    try: return rd(AIExperimentService.run(db,x,payload))
    except ValueError as e: raise HTTPException(400,str(e))
