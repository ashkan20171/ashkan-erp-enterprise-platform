from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.orm import Session
from backend.app.models.accounting_core import Account, FiscalPeriod, Journal, JournalLine
from backend.app.schemas.financial_statements import FinancialStatements, StatementLine, CashFlowSummary

class FinancialStatementsService:
    def __init__(self, db: Session): self.db = db

    def _period(self, period_id: int) -> FiscalPeriod:
        period = self.db.get(FiscalPeriod, period_id)
        if not period: raise HTTPException(404, 'Fiscal period not found')
        return period

    def _balances(self, period_id: int):
        rows = {}
        for a in self.db.query(Account).filter(Account.active == True).order_by(Account.code).all():
            rows[a.code] = {'account_code': a.code, 'account_name': a.name, 'type': a.account_type, 'normal': a.normal_balance, 'debit': Decimal('0'), 'credit': Decimal('0')}
        q = self.db.query(JournalLine).join(Journal).filter(Journal.status == 'posted', Journal.period_id == period_id).all()
        for line in q:
            if line.account_code in rows:
                rows[line.account_code]['debit'] += line.debit or Decimal('0')
                rows[line.account_code]['credit'] += line.credit or Decimal('0')
        return rows

    def statements(self, period_id: int):
        period = self._period(period_id)
        rows = self._balances(period_id)
        def amount(r): return (r['debit'] - r['credit']) if r['normal'] == 'debit' else (r['credit'] - r['debit'])
        def group(types): return [StatementLine(account_code=r['account_code'], account_name=r['account_name'], amount=amount(r)) for r in rows.values() if r['type'] in types and amount(r) != 0]
        revenue = group({'revenue'}); expenses = group({'expense'}); assets = group({'asset'}); liabilities = group({'liability'}); equity = group({'equity'})
        total_revenue = sum((x.amount for x in revenue), Decimal('0'))
        total_expenses = sum((x.amount for x in expenses), Decimal('0'))
        net_income = total_revenue - total_expenses
        total_assets = sum((x.amount for x in assets), Decimal('0'))
        total_liabilities = sum((x.amount for x in liabilities), Decimal('0'))
        total_equity = sum((x.amount for x in equity), Decimal('0')) + net_income
        return FinancialStatements(period_id=period.id, period_name=period.name, revenue=revenue, expenses=expenses, assets=assets, liabilities=liabilities, equity=equity, total_revenue=total_revenue, total_expenses=total_expenses, net_income=net_income, total_assets=total_assets, total_liabilities=total_liabilities, total_equity=total_equity, balanced=total_assets == total_liabilities + total_equity)

    def cash_flow(self, period_id: int):
        period = self._period(period_id)
        cash_codes = {a.code for a in self.db.query(Account).filter(Account.active == True).filter(Account.code.in_(['1100','1110'])).all()}
        opening = Decimal('0')
        inflow = Decimal('0'); outflow = Decimal('0')
        lines = self.db.query(JournalLine).join(Journal).filter(Journal.status == 'posted', Journal.period_id == period_id, JournalLine.account_code.in_(cash_codes)).all()
        for line in lines:
            inflow += line.debit or Decimal('0'); outflow += line.credit or Decimal('0')
        return CashFlowSummary(period_id=period.id, opening_cash=opening, inflow=inflow, outflow=outflow, net_cash_change=inflow-outflow, closing_cash=inflow-outflow)
