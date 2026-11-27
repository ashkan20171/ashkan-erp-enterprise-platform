from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_lifecycle import AIModelLifecycle, AIDriftMonitor, AIIncident
from app.services.ai_lifecycle import AILifecycleService

router=APIRouter(prefix='/api/v1/ai-lifecycle',tags=['AI Lifecycle & Monitoring'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')

def lifecycle_dict(x):
    return {'id':x.id,'model_id':x.model_id,'version':x.version,'owner':x.owner,'status':x.status,'approval_status':x.approval_status,'deployment_environment':x.deployment_environment,'approved_by':x.approved_by,'deployed_at':x.deployed_at,'created_at':x.created_at}
def drift_dict(x):
    return {'id':x.id,'model_id':x.model_id,'drift_score':x.drift_score,'bias_score':x.bias_score,'data_quality_score':x.data_quality_score,'threshold':x.threshold,'status':x.status,'metrics':x.metrics,'created_at':x.created_at}
def incident_dict(x):
    return {'id':x.id,'model_id':x.model_id,'title':x.title,'category':x.category,'severity':x.severity,'status':x.status,'root_cause':x.root_cause,'containment':x.containment,'details':x.details,'created_at':x.created_at,'resolved_at':x.resolved_at}

@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AILifecycleService.overview(db)
@router.post('/scan')
def scan(db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return AILifecycleService.continuous_scan(db)
@router.get('/lifecycle')
def lifecycle(db:Session=Depends(get_db)): return [lifecycle_dict(x) for x in db.query(AIModelLifecycle).order_by(AIModelLifecycle.id.desc()).all()]
@router.post('/lifecycle')
def create_lifecycle(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=AILifecycleService.register_lifecycle(db,payload); return lifecycle_dict(x)
@router.post('/lifecycle/{item_id}/approve')
def approve(item_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIModelLifecycle,item_id)
    if not x: raise HTTPException(404,'Lifecycle record not found')
    return lifecycle_dict(AILifecycleService.approve_lifecycle(db,x,getattr(user,'username',None) or (user.get('username') if isinstance(user,dict) else 'admin')))
@router.post('/lifecycle/{item_id}/deploy')
def deploy(item_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIModelLifecycle,item_id)
    if not x: raise HTTPException(404,'Lifecycle record not found')
    try: return lifecycle_dict(AILifecycleService.deploy_lifecycle(db,x))
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/drift')
def drift(db:Session=Depends(get_db)): return [drift_dict(x) for x in db.query(AIDriftMonitor).order_by(AIDriftMonitor.id.desc()).limit(100).all()]
@router.post('/drift')
def record_drift(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return drift_dict(AILifecycleService.record_drift(db,payload))
@router.get('/incidents')
def incidents(db:Session=Depends(get_db)): return [incident_dict(x) for x in db.query(AIIncident).order_by(AIIncident.id.desc()).limit(100).all()]
@router.post('/incidents')
def create_incident(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    return incident_dict(AILifecycleService.create_incident(db,payload))
@router.post('/incidents/{incident_id}/resolve')
def resolve_incident(incident_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIIncident,incident_id)
    if not x: raise HTTPException(404,'Incident not found')
    return incident_dict(AILifecycleService.resolve_incident(db,x))
