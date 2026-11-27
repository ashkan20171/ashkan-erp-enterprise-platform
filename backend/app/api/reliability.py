from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.reliability import Incident, SLOTarget
from backend.app.models.security import SecurityEvent
from backend.app.core.security import get_current_user, require_admin

router = APIRouter(prefix='/api/v1/reliability', tags=['reliability'])

class IncidentCreate(BaseModel):
    title: str = Field(min_length=4, max_length=180)
    service: str = Field(default='ERP Core', max_length=80)
    severity: str = Field(default='medium', pattern='^(low|medium|high|critical)$')
    description: str = Field(default='', max_length=4000)

class IncidentUpdate(BaseModel):
    status: str = Field(pattern='^(open|investigating|mitigated|resolved)$')
    owner: str | None = Field(default=None, max_length=80)
    resolution: str | None = Field(default=None, max_length=4000)

class SLOUpdate(BaseModel):
    availability_target: int = Field(ge=90, le=100)
    response_time_target_ms: int = Field(ge=50, le=10000)
    error_budget_percent: int = Field(ge=0, le=10)

@router.get('/overview')
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Incident).all()
    since = datetime.utcnow() - timedelta(days=30)
    recent = [x for x in rows if x.created_at >= since]
    targets = db.query(SLOTarget).order_by(SLOTarget.service).all()
    if not targets:
        for name in ['ERP Core', 'API Gateway', 'Database', 'Background Workers']:
            db.add(SLOTarget(service=name))
        db.commit(); targets = db.query(SLOTarget).order_by(SLOTarget.service).all()
    return {'open_incidents': sum(x.status != 'resolved' for x in rows), 'critical_incidents': sum(x.severity == 'critical' and x.status != 'resolved' for x in rows), 'resolved_30d': sum(x.status == 'resolved' and x.resolved_at and x.resolved_at >= since for x in rows), 'incidents_30d': len(recent), 'targets': [{'id':x.id,'service':x.service,'availability_target':x.availability_target,'response_time_target_ms':x.response_time_target_ms,'error_budget_percent':x.error_budget_percent} for x in targets], 'recent_incidents': [_serialize(x) for x in db.query(Incident).order_by(Incident.created_at.desc()).limit(8).all()]}

def _serialize(x):
    return {'id':x.id,'title':x.title,'service':x.service,'severity':x.severity,'status':x.status,'owner':x.owner,'description':x.description,'resolution':x.resolution,'created_at':x.created_at.isoformat(),'resolved_at':x.resolved_at.isoformat() if x.resolved_at else None}

@router.get('/incidents')
def incidents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [_serialize(x) for x in db.query(Incident).order_by(Incident.created_at.desc()).all()]

@router.post('/incidents')
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = Incident(title=payload.title, service=payload.service, severity=payload.severity, description=payload.description, owner=user.username)
    db.add(row); db.flush(); db.add(SecurityEvent(actor=user.username,event_type='incident_created',severity=payload.severity,detail=f'Incident #{row.id}: {row.title}',ip_address='application'))
    db.commit(); db.refresh(row); return _serialize(row)

@router.patch('/incidents/{incident_id}')
def update_incident(incident_id: int, payload: IncidentUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    row = db.get(Incident, incident_id)
    if not row: raise HTTPException(404, 'Incident not found')
    row.status = payload.status
    if payload.owner is not None: row.owner = payload.owner
    if payload.resolution is not None: row.resolution = payload.resolution
    row.resolved_at = datetime.utcnow() if payload.status == 'resolved' else None
    db.add(SecurityEvent(actor=admin.username,event_type='incident_updated',severity='info',detail=f'Incident #{row.id} status={row.status}',ip_address='application'))
    db.commit(); db.refresh(row); return _serialize(row)

@router.put('/slo/{target_id}')
def update_slo(target_id: int, payload: SLOUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    row = db.get(SLOTarget, target_id)
    if not row: raise HTTPException(404, 'SLO target not found')
    row.availability_target=payload.availability_target; row.response_time_target_ms=payload.response_time_target_ms; row.error_budget_percent=payload.error_budget_percent
    db.add(SecurityEvent(actor=admin.username,event_type='slo_policy_updated',severity='warning',detail=f'SLO updated for {row.service}',ip_address='application'))
    db.commit(); return {'message':'SLO target updated'}
