from decimal import Decimal
from pydantic import BaseModel

class ClosingPreview(BaseModel):
    period_id:int; period_name:str; status:str; net_income:Decimal; revenue:Decimal; expenses:Decimal; balanced:bool; can_close:bool; retained_earnings_code:str='3200'; message:str
class YearEndResult(BaseModel):
    period_id:int; closing_journal_id:int; journal_no:str; next_period_id:int; next_period_code:str; next_period_name:str; status:str; message:str
class AuditFinding(BaseModel):
    code:str; severity:str; title:str; detail:str; recommendation:str
class AuditResult(BaseModel):
    period_id:int; score:int; risk_level:str; findings:list[AuditFinding]
