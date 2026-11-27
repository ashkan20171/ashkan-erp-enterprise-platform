from __future__ import annotations
import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.app.models.workflow import WorkflowRule, WorkflowExecution
from backend.app.services.event_bus import enqueue
from backend.app.services.audit import record


def _matches(pattern: str, event_type: str) -> bool:
    pattern = (pattern or '').strip()
    if pattern == '*' or pattern == event_type:
        return True
    if pattern.endswith('.*'):
        return event_type.startswith(pattern[:-1])
    return False


def execute_event_rules(db: Session, event: dict) -> int:
    event_type = event.get('event_type', '')
    event_id = event.get('event_id', '')
    rules = db.query(WorkflowRule).filter(WorkflowRule.enabled == True).all()  # noqa: E712
    matched = 0
    for rule in rules:
        if not _matches(rule.event_pattern, event_type):
            continue
        matched += 1
        execution = WorkflowExecution(rule_id=rule.id, event_id=event_id, event_type=event_type, action_type=rule.action_type, status='success')
        try:
            config = json.loads(rule.action_config or '{}')
            if rule.action_type == 'emit_event':
                new_type = config.get('event_type')
                if not new_type:
                    raise ValueError('action_config.event_type is required')
                payload = dict(config.get('payload') or {})
                payload.setdefault('source_event_id', event_id)
                payload.setdefault('source_event_type', event_type)
                enqueue(db, new_type, config.get('aggregate_type', event.get('aggregate_type', 'workflow')), str(config.get('aggregate_id', event.get('aggregate_id', 'workflow'))), payload)
                execution.detail = f'Emitted {new_type}'
            elif rule.action_type == 'audit':
                record(db, 'workflow-engine', config.get('action', 'workflow.event'), config.get('module', 'workflow'), f'{event_type} / {event_id}')
                execution.detail = 'Audit record created'
            elif rule.action_type == 'notify':
                execution.detail = config.get('message', f'Notification triggered for {event_type}')
            elif rule.action_type == 'log':
                execution.detail = config.get('message', f'Workflow matched {event_type}')
            else:
                raise ValueError(f'Unsupported action type: {rule.action_type}')
            rule.executions += 1
            rule.last_executed_at = datetime.now(timezone.utc)
        except Exception as exc:
            execution.status = 'failed'
            execution.detail = str(exc)[:1000]
            rule.failures += 1
        db.add(execution)
    if matched:
        db.commit()
    return matched


def overview(db: Session):
    rules = db.query(WorkflowRule).all()
    return {
        'rules': len(rules),
        'enabled': sum(1 for r in rules if r.enabled),
        'executions': sum(r.executions for r in rules),
        'failures': sum(r.failures for r in rules),
        'event_patterns': sorted({r.event_pattern for r in rules}),
    }
