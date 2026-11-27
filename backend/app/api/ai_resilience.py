from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.ai_resilience import AIResiliencePolicy, AIChaosExperiment, AIResilienceDrill
from app.services.ai_resilience import AIResilience

router = APIRouter(prefix='/api/v1/ai-resilience', tags=['AI Global Resilience & Chaos Engineering'])
def admin(user): return getattr(user, 'role', None) == 'admin' or (isinstance(user, dict) and user.get('role') == 'admin')
def serialize(row): return {c.name: getattr(row, c.name) for c in row.__table__.columns}
def require_admin(user):
    if not admin(user): raise HTTPException(403, 'Admin permission required')

@router.get('/overview')
def overview(db: Session = Depends(get_db)): return AIResilience.overview(db)
@router.get('/policies')
def policies(db: Session = Depends(get_db)): return [serialize(x) for x in db.query(AIResiliencePolicy).order_by(AIResiliencePolicy.id.desc()).all()]
@router.post('/policies')
def create_policy(payload: dict, db: Session = Depends(get_db), user=Depends(get_current_user)):
    require_admin(user)
    try: return serialize(AIResilience.create_policy(db, payload))
    except (ValueError, TypeError) as exc: raise HTTPException(400, str(exc))
@router.get('/experiments')
def experiments(db: Session = Depends(get_db)): return [serialize(x) for x in db.query(AIChaosExperiment).order_by(AIChaosExperiment.id.desc()).limit(200).all()]
@router.post('/experiments')
def create_experiment(payload: dict, db: Session = Depends(get_db), user=Depends(get_current_user)):
    require_admin(user)
    try: return serialize(AIResilience.create_experiment(db, payload))
    except (ValueError, TypeError) as exc: raise HTTPException(400, str(exc))
@router.post('/experiments/{experiment_id}/simulate')
def simulate(experiment_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    require_admin(user)
    try: return serialize(AIResilience.simulate(db, experiment_id))
    except ValueError as exc: raise HTTPException(400, str(exc))
@router.post('/experiments/{experiment_id}/execute')
def execute(experiment_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(get_current_user)):
    require_admin(user)
    try: return serialize(AIResilience.approve_and_run(db, experiment_id, bool(payload.get('approved', False))))
    except ValueError as exc: raise HTTPException(400, str(exc))
@router.post('/experiments/{experiment_id}/abort')
def abort(experiment_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    require_admin(user)
    try: return serialize(AIResilience.abort(db, experiment_id))
    except ValueError as exc: raise HTTPException(400, str(exc))
@router.get('/drills')
def drills(db: Session = Depends(get_db)): return [serialize(x) for x in db.query(AIResilienceDrill).order_by(AIResilienceDrill.id.desc()).limit(200).all()]
