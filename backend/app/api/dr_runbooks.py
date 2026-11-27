from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.services.dr_runbooks import DRRunbooks

router=APIRouter(prefix='/api/v1/dr-runbooks',tags=['Disaster Recovery Runbooks'])
def require_admin(user):
    role=user.get('role') if isinstance(user,dict) else getattr(user,'role',None)
    if role!='admin': raise HTTPException(403,'Admin permission required')
@router.get('/overview')
def overview(db:Session=Depends(get_db),user=Depends(get_current_user)):
    return DRRunbooks.overview(db)
@router.post('/generate')
def generate(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRRunbooks.generate(db,payload)
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/{runbook_id}/simulate')
def simulate(runbook_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRRunbooks.simulate(db,runbook_id,payload)
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/{runbook_id}/approve')
def approve(runbook_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRRunbooks.approve(db,runbook_id,user)
    except ValueError as exc: raise HTTPException(400,str(exc))
