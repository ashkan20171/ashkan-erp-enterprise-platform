from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.schemas.accounting_core import *
from backend.app.services.accounting_core import AccountingCoreService
from backend.app.services.audit import record
router=APIRouter(prefix='/api/v1/accounting-core',tags=['accounting-core'])
@router.get('/summary',response_model=AccountingSummary)
def summary(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).summary()
@router.get('/accounts',response_model=list[AccountOut])
def accounts(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).accounts()
@router.get('/periods',response_model=list[PeriodOut])
def periods(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).periods()
@router.get('/journals',response_model=list[JournalOut])
def journals(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).journals()
@router.post('/journals',response_model=JournalOut)
def create(payload:JournalCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=AccountingCoreService(db).create_journal(payload,user.username); record(db,user.username,'create_journal','accounting',item.journal_no); return item
@router.post('/journals/{journal_id}/post',response_model=JournalOut)
def post(journal_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    item=AccountingCoreService(db).post(journal_id,user.username); record(db,user.username,'post_journal','accounting',item.journal_no); return item
@router.post('/journals/{journal_id}/unpost',response_model=JournalOut)
def unpost(journal_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    item=AccountingCoreService(db).unpost(journal_id); record(db,user.username,'unpost_journal','accounting',item.journal_no); return item
@router.get('/ledger',response_model=list[LedgerRow])
def ledger(account_code:str|None=None,db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).ledger(account_code)
@router.get('/trial-balance',response_model=list[TrialBalanceRow])
def trial_balance(db:Session=Depends(get_db),_:User=Depends(get_current_user)): return AccountingCoreService(db).trial_balance()
