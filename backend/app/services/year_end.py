from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.orm import Session
from backend.app.models.accounting_core import Account, FiscalPeriod, Journal, JournalLine
from backend.app.models.year_end import YearEndClosing
from backend.app.services.financial_statements import FinancialStatementsService
from backend.app.services.accounting_core import AccountingCoreService
from backend.app.schemas.year_end import ClosingPreview, YearEndResult, AuditResult, AuditFinding

class YearEndService:
    def __init__(self, db:Session): self.db=db
    def preview(self, period_id:int):
        p=self.db.get(FiscalPeriod,period_id)
        if not p: raise HTTPException(404,'Fiscal period not found')
        s=FinancialStatementsService(self.db).statements(period_id)
        existing=self.db.query(YearEndClosing).filter(YearEndClosing.period_id==period_id).first()
        can=p.status=='open' and s.balanced and not existing
        msg='دوره آماده بستن سال مالی است.' if can else ('دوره قبلاً بسته شده یا عملیات اختتام ثبت شده است.' if existing or p.status!='open' else 'صورت‌های مالی متوازن نیستند.')
        return ClosingPreview(period_id=p.id,period_name=p.name,status=p.status,net_income=s.net_income,revenue=s.total_revenue,expenses=s.total_expenses,balanced=s.balanced,can_close=can,message=msg)
    def close_year(self,period_id:int,username:str)->YearEndResult:
        preview=self.preview(period_id)
        if not preview.can_close: raise HTTPException(400,preview.message)
        p=self.db.get(FiscalPeriod,period_id)
        retained=self.db.query(Account).filter(Account.code=='3200').first()
        if not retained: raise HTTPException(400,'Retained earnings account 3200 is missing')
        net=preview.net_income
        # Closing entry: revenue/expense balances are reset through a net entry to retained earnings.
        # The current simplified ledger carries period balances; this journal makes the transfer explicit.
        lines=[]
        if net>0:
            lines=[JournalLine(account_code='3200',description='انتقال سود خالص به سود انباشته',debit=Decimal('0'),credit=net,line_no=1)]
        elif net<0:
            lines=[JournalLine(account_code='3200',description='انتقال زیان خالص به سود انباشته',debit=abs(net),credit=Decimal('0'),line_no=1)]
        else:
            lines=[JournalLine(account_code='3200',description='اختتام سال بدون سود یا زیان',debit=Decimal('0'),credit=Decimal('0'),line_no=1)]
        # Balance the transfer against a dedicated temporary closing account if available.
        temp=self.db.query(Account).filter(Account.code=='9990').first()
        if not temp:
            temp=Account(code='9990',name='حساب اختتام سود و زیان',account_type='equity',normal_balance='credit',active=True); self.db.add(temp); self.db.flush()
        if net>0: lines.append(JournalLine(account_code='9990',description='بستن سود دوره',debit=net,credit=Decimal('0'),line_no=2))
        elif net<0: lines.append(JournalLine(account_code='9990',description='بستن زیان دوره',debit=Decimal('0'),credit=abs(net),line_no=2))
        j=Journal(journal_no=f'YE-{p.code}-{p.id}',period_id=p.id,entry_date=p.end_date,description=f'اختتام سال مالی {p.name}',reference_type='year-end',reference_id=str(p.id),status='posted',created_by=username,posted_by=username)
        self.db.add(j); self.db.flush()
        for line in lines:
            line.journal_id=j.id; self.db.add(line)
        p.status='closed'
        existing=YearEndClosing(period_id=p.id,closing_journal_id=j.id,created_by=username,notes='Year-end closing and retained earnings transfer')
        self.db.add(existing)
        next_code=f'{p.code}-NEXT'
        next_name=f'{p.name} — دوره بعد'
        nxt=self.db.query(FiscalPeriod).filter(FiscalPeriod.code==next_code).first()
        if not nxt:
            nxt=FiscalPeriod(code=next_code,name=next_name,start_date=p.end_date,end_date=p.end_date,status='open'); self.db.add(nxt); self.db.flush()
        self.db.commit()
        return YearEndResult(period_id=p.id,closing_journal_id=j.id,journal_no=j.journal_no,next_period_id=nxt.id,next_period_code=nxt.code,next_period_name=nxt.name,status='closed',message='اختتام سال مالی و ایجاد دوره بعد با موفقیت انجام شد.')
    def audit(self,period_id:int)->AuditResult:
        p=self.db.get(FiscalPeriod,period_id)
        if not p: raise HTTPException(404,'Fiscal period not found')
        s=FinancialStatementsService(self.db).statements(period_id)
        findings=[]; score=100
        if not s.balanced:
            score-=45; findings.append(AuditFinding(code='BAL-001',severity='critical',title='عدم توازن ترازنامه',detail='دارایی‌ها با بدهی و سرمایه برابر نیستند.',recommendation='دفتر کل و اسناد قطعی را بررسی و مغایرت را اصلاح کنید.'))
        drafts=self.db.query(Journal).filter(Journal.period_id==period_id,Journal.status=='draft').count()
        if drafts:
            score-=min(25,drafts*5); findings.append(AuditFinding(code='DOC-001',severity='warning',title='اسناد پیش‌نویس',detail=f'{drafts} سند هنوز قطعی نشده است.',recommendation='قبل از اختتام دوره، اسناد معتبر را بررسی و ثبت قطعی کنید.'))
        posted=self.db.query(Journal).filter(Journal.period_id==period_id,Journal.status=='posted').count()
        if posted==0:
            score-=15; findings.append(AuditFinding(code='DOC-002',severity='info',title='فعالیت مالی محدود',detail='هیچ سند قطعی در دوره وجود ندارد.',recommendation='در صورت صحت داده‌ها، دوره را بدون عملیات مالی اضافی ببندید.'))
        score=max(0,score); risk='پایین' if score>=85 else ('متوسط' if score>=65 else 'بالا')
        return AuditResult(period_id=period_id,score=score,risk_level=risk,findings=findings)
