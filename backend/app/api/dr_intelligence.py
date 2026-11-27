from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.dr_intelligence import DRRiskAssessment
from backend.app.services.dr_intelligence import DRIntelligence

router=APIRouter(prefix='/api/v1/dr-intelligence',tags=['Predictive Disaster Recovery Intelligence'])
def require_admin(user):
    if getattr(user,'role',None)!='admin' and not (isinstance(user,dict) and user.get('role')=='admin'):
        raise HTTPException(403,'Admin permission required')
@router.get('/overview')
def overview(db:Session=Depends(get_db),user=Depends(get_current_user)):
    return DRIntelligence.overview(db)
@router.post('/analyze')
def analyze(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRIntelligence.analyze(db,payload.get('window_hours',168))
    except (ValueError,TypeError) as exc: raise HTTPException(400,str(exc))
@router.get('/history')
def history(db:Session=Depends(get_db),user=Depends(get_current_user)):
    return [DRIntelligence.serialize(x) for x in db.query(DRRiskAssessment).order_by(DRRiskAssessment.id.desc()).limit(100).all()]
