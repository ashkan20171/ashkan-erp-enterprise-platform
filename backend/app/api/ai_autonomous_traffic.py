from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_autonomous_traffic import AIAutonomousTrafficPolicy, AIAutonomousTrafficAction
from app.services.ai_autonomous_traffic import AIAutonomousTraffic
router=APIRouter(prefix='/api/v1/ai-autonomous-traffic',tags=['AI Autonomous Global Traffic'])
def admin(u): return getattr(u,'role',None)=='admin' or (isinstance(u,dict) and u.get('role')=='admin')
def ser(x): return {c.name:getattr(x,c.name) for c in x.__table__.columns}
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return AIAutonomousTraffic.overview(db)
@router.get('/policies')
def policies(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIAutonomousTrafficPolicy).order_by(AIAutonomousTrafficPolicy.id.desc()).all()]
@router.post('/policies')
def create(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ser(AIAutonomousTraffic.create_policy(db,payload))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/simulate')
def simulate(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return AIAutonomousTraffic.simulate(db,payload.get('policy_id'))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/execute/{action_id}')
def execute(action_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ser(AIAutonomousTraffic.execute(db,action_id,bool(payload.get('approve',False))))
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/monitor/{action_id}')
def monitor(action_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return AIAutonomousTraffic.monitor_and_rollback(db,action_id)
    except ValueError as e: raise HTTPException(400,str(e))
@router.post('/rollback/{action_id}')
def rollback(action_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not admin(user): raise HTTPException(403,'Admin permission required')
    try: return ser(AIAutonomousTraffic.rollback(db,action_id))
    except ValueError as e: raise HTTPException(400,str(e))
@router.get('/actions')
def actions(db:Session=Depends(get_db)): return [ser(x) for x in db.query(AIAutonomousTrafficAction).order_by(AIAutonomousTrafficAction.id.desc()).limit(200).all()]
