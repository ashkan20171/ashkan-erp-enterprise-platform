from datetime import datetime, timezone
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.app.models.accounting_core import Account, FiscalPeriod, Journal, JournalLine
from backend.app.schemas.accounting_core import JournalCreate

class AccountingCoreService:
    def __init__(self, db: Session): self.db = db

    def accounts(self): return self.db.query(Account).filter(Account.active == True).order_by(Account.code).all()
    def periods(self): return self.db.query(FiscalPeriod).order_by(FiscalPeriod.code.desc()).all()
    def journals(self):
        journals = self.db.query(Journal).order_by(Journal.id.desc()).all()
        for j in journals: j.lines = self.db.query(JournalLine).filter(JournalLine.journal_id == j.id).order_by(JournalLine.line_no).all()
        return journals
    def summary(self):
        total_d = self.db.query(func.coalesce(func.sum(JournalLine.debit), 0)).join(Journal).filter(Journal.status == 'posted').scalar() or 0
        total_c = self.db.query(func.coalesce(func.sum(JournalLine.credit), 0)).join(Journal).filter(Journal.status == 'posted').scalar() or 0
        return {'accounts': self.db.query(Account).count(), 'draft_journals': self.db.query(Journal).filter(Journal.status=='draft').count(), 'posted_journals': self.db.query(Journal).filter(Journal.status=='posted').count(), 'total_debit': Decimal(str(total_d)), 'total_credit': Decimal(str(total_c)), 'balanced': Decimal(str(total_d)) == Decimal(str(total_c))}

    def create_journal(self, payload: JournalCreate, username: str):
        period = self.db.get(FiscalPeriod, payload.period_id)
        if not period or period.status != 'open': raise HTTPException(400, 'Fiscal period is not open')
        codes = {a.code for a in self.accounts()}
        if any(x.account_code not in codes for x in payload.lines): raise HTTPException(400, 'One or more account codes are invalid')
        total_d = sum((x.debit for x in payload.lines), Decimal('0')); total_c = sum((x.credit for x in payload.lines), Decimal('0'))
        if total_d <= 0 or total_c <= 0 or total_d != total_c: raise HTTPException(400, 'Journal must be balanced: debit must equal credit and be greater than zero')
        if any(x.debit > 0 and x.credit > 0 for x in payload.lines): raise HTTPException(400, 'A line cannot contain both debit and credit')
        no = f'JE-{datetime.now().strftime("%Y%m%d%H%M%S%f")[-14:]}'
        j = Journal(journal_no=no, period_id=payload.period_id, entry_date=payload.entry_date.isoformat(), description=payload.description, reference_type=payload.reference_type, reference_id=payload.reference_id, status='draft', created_by=username)
        self.db.add(j); self.db.flush()
        for i, line in enumerate(payload.lines, 1): self.db.add(JournalLine(journal_id=j.id, account_code=line.account_code, description=line.description, debit=line.debit, credit=line.credit, line_no=i))
        self.db.commit(); self.db.refresh(j); j.lines = self.db.query(JournalLine).filter(JournalLine.journal_id==j.id).order_by(JournalLine.line_no).all(); return j

    def post(self, journal_id: int, username: str):
        j = self.db.get(Journal, journal_id)
        if not j: raise HTTPException(404, 'Journal not found')
        if j.status != 'draft': raise HTTPException(400, 'Only draft journals can be posted')
        period = self.db.get(FiscalPeriod, j.period_id)
        if not period or period.status != 'open': raise HTTPException(400, 'Fiscal period is not open')
        lines = self.db.query(JournalLine).filter(JournalLine.journal_id==j.id).all()
        if sum((x.debit for x in lines), Decimal('0')) != sum((x.credit for x in lines), Decimal('0')): raise HTTPException(400, 'Journal is not balanced')
        j.status='posted'; j.posted_by=username; j.posted_at=datetime.now(timezone.utc); self.db.commit(); self.db.refresh(j); j.lines=lines; return j

    def unpost(self, journal_id: int):
        j=self.db.get(Journal,journal_id)
        if not j: raise HTTPException(404,'Journal not found')
        if j.status!='posted': raise HTTPException(400,'Only posted journals can be unposted')
        j.status='draft'; j.posted_by=None; j.posted_at=None; self.db.commit(); self.db.refresh(j); j.lines=self.db.query(JournalLine).filter(JournalLine.journal_id==j.id).order_by(JournalLine.line_no).all(); return j

    def ledger(self, account_code: str|None = None):
        q=self.db.query(Journal, JournalLine, Account).join(JournalLine, JournalLine.journal_id==Journal.id).join(Account, Account.code==JournalLine.account_code).filter(Journal.status=='posted')
        if account_code: q=q.filter(JournalLine.account_code==account_code)
        return [{'journal_no':j.journal_no,'entry_date':j.entry_date,'description':j.description,'account_code':l.account_code,'account_name':a.name,'debit':l.debit,'credit':l.credit} for j,l,a in q.order_by(Journal.id.desc(),JournalLine.line_no).all()]

    def trial_balance(self):
        rows={a.code:{'account_code':a.code,'account_name':a.name,'debit':Decimal('0'),'credit':Decimal('0')} for a in self.accounts()}
        for l in self.db.query(JournalLine).join(Journal).filter(Journal.status=='posted').all():
            if l.account_code in rows: rows[l.account_code]['debit'] += l.debit or Decimal('0'); rows[l.account_code]['credit'] += l.credit or Decimal('0')
        return [{**r,'balance':r['debit']-r['credit']} for r in rows.values() if r['debit'] or r['credit']]
