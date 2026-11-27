from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_serving import AIServiceEndpoint, AIServingProbe, AIServingAction
from app.services.ai_serving import AIServingService
router=APIRouter(prefix='/api/v1/ai-serving',tags=['AI Model Serving Control Plane'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ed(x): return {'id':x.id,'name':x.name,'model_id':x.model_id,'version_id':x.version_id,'environment':x.environment,'strategy':x.strategy,'traffic_percent':x.traffic_percent,'replicas':x.replicas,'status':x.status,'enabled':x.enabled,'endpoint_url':x.endpoint_url,'created_at':x.created_at}
def pd(x): return {'id':x.id,'endpoint_id':x.endpoint_id,'latency_ms':x.latency_ms,'error_rate':x.error_rate,'saturation':x.saturation,'health':x.health,'metrics':x.metrics,'created_at':x.created_at}
def ad(x): return {'id':x.id,'endpoint_id':x.endpoint_id,'action':x.action,'detail':x.detail,'created_at':x.created_at}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIServingService.overview(db)
@router.get('/endpoints')
def endpoints(db:Session=Depends(get_db)): return [ed(x) for x in db.query(AIServiceEndpoint).order_by(AIServiceEndpoint.id.desc()).limit(200).all()]
@router.post('/endpoints')
def create(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ed(AIServingService.create(db,payload))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/endpoints/{endpoint_id}/probe')
def probe(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIServiceEndpoint,endpoint_id)
    if not x: raise HTTPException(404,'Endpoint not found')
    try: return pd(AIServingService.probe(db,x,payload))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/endpoints/{endpoint_id}/scale')
def scale(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIServiceEndpoint,endpoint_id)
    if not x: raise HTTPException(404,'Endpoint not found')
    try: return ed(AIServingService.scale(db,x,payload.get('replicas',1))[0])
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/endpoints/{endpoint_id}/traffic')
def traffic(endpoint_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIServiceEndpoint,endpoint_id)
    if not x: raise HTTPException(404,'Endpoint not found')
    try: return ed(AIServingService.set_traffic(db,x,payload.get('traffic_percent',100))[0])
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/endpoints/{endpoint_id}/toggle')
def toggle(endpoint_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIServiceEndpoint,endpoint_id)
    if not x: raise HTTPException(404,'Endpoint not found')
    return ed(AIServingService.toggle(db,x))
@router.post('/endpoints/{endpoint_id}/rollback')
def rollback(endpoint_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    x=db.get(AIServiceEndpoint,endpoint_id)
    if not x: raise HTTPException(404,'Endpoint not found')
    return ed(AIServingService.rollback(db,x))
@router.get('/probes')
def probes(db:Session=Depends(get_db)): return [pd(x) for x in db.query(AIServingProbe).order_by(AIServingProbe.id.desc()).limit(200).all()]
@router.get('/actions')
def actions(db:Session=Depends(get_db)): return [ad(x) for x in db.query(AIServingAction).order_by(AIServingAction.id.desc()).limit(200).all()]
