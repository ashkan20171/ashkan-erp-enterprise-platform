from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.bpm_optimization import BPMOptimizationRun, BPMOptimizationDecision
from app.services.bpm_optimization import BPMOptimization

router = APIRouter(prefix='/api/v1/bpm-optimization', tags=['BPM Optimization'])

def is_admin(user):
    return (getattr(user,'role',None) or (user.get('role') if isinstance(user,dict) else None)) == 'admin'

@router.get('/analyze')
def analyze(db: Session = Depends(get_db)):
    return BPMOptimization.analyze(db)

@router.get('/history')
def history(db: Session = Depends(get_db)):
    return [{'id':r.id,'optimization_score':r.optimization_score,'created_at':r.created_at,'recommendations':r.recommendations} for r in db.query(BPMOptimizationRun).order_by(BPMOptimizationRun.id.desc()).limit(20).all()]

@router.post('/simulate')
def simulate(payload: dict, db: Session = Depends(get_db)):
    base = BPMOptimization.baseline(db)
    return BPMOptimization.simulate(base, payload)

@router.post('/decisions')
def decision(payload: dict, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if not is_admin(user): raise HTTPException(403, 'Admin permission required')
    run_id = int(payload.get('run_id', 0)); title = payload.get('title')
    if not run_id or not title: raise HTTPException(400, 'run_id and title are required')
    item = BPMOptimizationDecision(run_id=run_id,title=title,decision=payload.get('decision','proposed'),owner=payload.get('owner'),notes=payload.get('notes'))
    db.add(item); db.commit(); db.refresh(item)
    return {'id':item.id,'status':'recorded'}

@router.get('/decisions')
def decisions(db: Session = Depends(get_db)):
    return [{'id':x.id,'run_id':x.run_id,'title':x.title,'decision':x.decision,'owner':x.owner,'notes':x.notes,'created_at':x.created_at} for x in db.query(BPMOptimizationDecision).order_by(BPMOptimizationDecision.id.desc()).limit(100).all()]
