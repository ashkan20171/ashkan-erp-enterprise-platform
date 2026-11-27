from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.services.dr_execution import DRExecutionService

router=APIRouter(prefix='/api/v1/dr-execution',tags=['Disaster Recovery Execution'])
def require_admin(user):
    role=user.get('role') if isinstance(user,dict) else getattr(user,'role',None)
    if role!='admin': raise HTTPException(403,'Admin permission required')
@router.get('/overview')
def overview(db:Session=Depends(get_db),user=Depends(get_current_user)):
    return DRExecutionService.overview(db)
@router.post('/runbooks/{runbook_id}/executions')
def create(runbook_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRExecutionService.create(db,runbook_id,payload)
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.get('/executions/{execution_id}')
def detail(execution_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    try: return DRExecutionService.detail(db,execution_id)
    except ValueError as exc: raise HTTPException(404,str(exc))
@router.post('/executions/{execution_id}/approve')
def approve(execution_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRExecutionService.approve(db,execution_id,user,str(payload.get('confirmation','')))
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/executions/{execution_id}/advance')
def advance(execution_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRExecutionService.advance(db,execution_id)
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/executions/{execution_id}/abort')
def abort(execution_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_admin(user)
    try: return DRExecutionService.abort(db,execution_id,user)
    except ValueError as exc: raise HTTPException(400,str(exc))
