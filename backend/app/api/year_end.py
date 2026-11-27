from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.schemas.year_end import ClosingPreview, YearEndResult, AuditResult
from backend.app.services.year_end import YearEndService
from backend.app.services.audit import record
router=APIRouter(prefix='/api/v1/year-end',tags=['year-end'])
@router.get('/preview',response_model=ClosingPreview)
def preview(period_id:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)): return YearEndService(db).preview(period_id)
@router.get('/audit',response_model=AuditResult)
def audit(period_id:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)): return YearEndService(db).audit(period_id)
@router.post('/close/{period_id}',response_model=YearEndResult)
def close(period_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    result=YearEndService(db).close_year(period_id,user.username); record(db,user.username,'year_end_close','accounting',result.journal_no); return result
