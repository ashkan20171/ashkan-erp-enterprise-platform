import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.core.security import get_current_user, require_admin
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.workflow import WorkflowRule, WorkflowExecution
from backend.app.services.workflow import overview

router = APIRouter(prefix='/api/v1/workflow-automation', tags=['workflow-automation'])

class RuleCreate(BaseModel):
    name: str = Field(min_length=3, max_length=160)
    event_pattern: str = Field(min_length=3, max_length=160)
    action_type: str = Field(pattern='^(emit_event|audit|notify|log)$')
    action_config: dict = Field(default_factory=dict)
    enabled: bool = True

@router.get('/overview')
def get_overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return overview(db)

@router.get('/rules')
def rules(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(WorkflowRule).order_by(WorkflowRule.id.desc()).all()
    return [{ 'id':r.id, 'name':r.name, 'event_pattern':r.event_pattern, 'action_type':r.action_type, 'action_config':json.loads(r.action_config or '{}'), 'enabled':r.enabled, 'executions':r.executions, 'failures':r.failures, 'last_executed_at':r.last_executed_at.isoformat() if r.last_executed_at else None } for r in rows]

@router.get('/executions')
def executions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(WorkflowExecution).order_by(WorkflowExecution.id.desc()).limit(50).all()
    return [{ 'id':r.id, 'rule_id':r.rule_id, 'event_id':r.event_id, 'event_type':r.event_type, 'status':r.status, 'action_type':r.action_type, 'detail':r.detail, 'created_at':r.created_at.isoformat() } for r in rows]

@router.post('/rules', dependencies=[Depends(require_admin)])
def create_rule(payload: RuleCreate, db: Session = Depends(get_db)):
    if db.query(WorkflowRule).filter(WorkflowRule.name == payload.name).first():
        raise HTTPException(409, 'Rule name already exists')
    row = WorkflowRule(name=payload.name, event_pattern=payload.event_pattern, action_type=payload.action_type, action_config=json.dumps(payload.action_config, ensure_ascii=False), enabled=payload.enabled)
    db.add(row); db.commit(); db.refresh(row)
    return {'id':row.id, 'message':'Workflow rule created'}

@router.patch('/rules/{rule_id}/toggle', dependencies=[Depends(require_admin)])
def toggle(rule_id: int, db: Session = Depends(get_db)):
    row = db.get(WorkflowRule, rule_id)
    if not row: raise HTTPException(404, 'Rule not found')
    row.enabled = not row.enabled; db.commit()
    return {'id':row.id, 'enabled':row.enabled}

@router.delete('/rules/{rule_id}', dependencies=[Depends(require_admin)])
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    row = db.get(WorkflowRule, rule_id)
    if not row: raise HTTPException(404, 'Rule not found')
    db.delete(row); db.commit(); return {'deleted': True}
