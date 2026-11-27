from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.models.accounting_core import FiscalPeriod
from backend.app.schemas.financial_statements import FinancialStatements, CashFlowSummary
from backend.app.services.financial_statements import FinancialStatementsService
from backend.app.services.audit import record
router=APIRouter(prefix='/api/v1/financial-statements',tags=['financial-statements'])

@router.get('',response_model=FinancialStatements)
def statements(period_id:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    return FinancialStatementsService(db).statements(period_id)

@router.get('/cash-flow',response_model=CashFlowSummary)
def cash_flow(period_id:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    return FinancialStatementsService(db).cash_flow(period_id)

@router.post('/periods/{period_id}/close')
def close_period(period_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    period=db.get(FiscalPeriod,period_id)
    if not period: return {'detail':'Fiscal period not found'}
    if period.status!='open': return {'detail':'Fiscal period is already closed'}
    statement=FinancialStatementsService(db).statements(period_id)
    if not statement.balanced:
        from fastapi import HTTPException
        raise HTTPException(400,'Financial statements are not balanced; period cannot be closed')
    period.status='closed'; db.commit(); record(db,user.username,'close_period','accounting',period.code)
    return {'period_id':period.id,'status':period.status,'message':'Fiscal period closed successfully'}
