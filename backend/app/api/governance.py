from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.iam import UserSession
from backend.app.models.security import SecurityPolicy, SecurityEvent
from backend.app.models.governance import GovernanceControl, ComplianceException
from backend.app.core.security import get_current_user, require_admin

router = APIRouter(prefix='/api/v1/governance', tags=['governance'])

class ExceptionCreate(BaseModel):
    control_code: str
    subject: str
    reason: str = Field(min_length=10, max_length=1000)
    expires_days: int = Field(default=30, ge=1, le=365)

class ControlUpdate(BaseModel):
    enabled: bool


def _event(db, actor, typ, detail='', request: Request | None = None, severity='info'):
    db.add(SecurityEvent(actor=actor, event_type=typ, severity=severity, detail=detail,
                         ip_address=request.client.host if request and request.client else 'unknown'))


def _policy(db):
    return db.query(SecurityPolicy).first() or SecurityPolicy()


def _ensure_controls(db):
    defaults = [
        ('MFA-COVERAGE', 'MFA coverage', 'identity', 'All privileged users should use MFA.', True, 'high'),
        ('PASSWORD-EXPIRY', 'Password lifecycle', 'identity', 'Passwords must comply with the configured expiration policy.', True, 'medium'),
        ('SESSION-LIMIT', 'Session governance', 'zero-trust', 'Users should not exceed the configured concurrent session limit.', True, 'medium'),
        ('RISK-THRESHOLD', 'Risk posture', 'zero-trust', 'Users above the configured risk threshold require review.', True, 'high'),
        ('ACCOUNT-LOCK', 'Account protection', 'identity', 'Repeated authentication failures must result in temporary lockout.', True, 'high'),
    ]
    for code,name,cat,desc,enabled,severity in defaults:
        if not db.query(GovernanceControl).filter(GovernanceControl.code == code).first():
            db.add(GovernanceControl(code=code,name=name,category=cat,description=desc,enabled=enabled,severity=severity))
    db.commit()


def _scan(db):
    policy = _policy(db)
    controls = {c.code: c for c in db.query(GovernanceControl).all()}
    users = db.query(User).all()
    findings=[]
    for u in users:
        if controls.get('MFA-COVERAGE') and controls['MFA-COVERAGE'].enabled and u.role == 'admin' and not u.mfa_enabled:
            findings.append({'control':'MFA-COVERAGE','severity':'high','subject':u.username,'message':'Administrator account does not have MFA enabled.','recommendation':'Enable MFA or document an approved exception.'})
        if controls.get('PASSWORD-EXPIRY') and controls['PASSWORD-EXPIRY'].enabled and u.password_expires_at and u.password_expires_at <= datetime.utcnow():
            findings.append({'control':'PASSWORD-EXPIRY','severity':'medium','subject':u.username,'message':'Password has expired.','recommendation':'Force a password change before privileged access.'})
        active = db.query(UserSession).filter(UserSession.user_id==u.id, UserSession.active==True, UserSession.revoked_at.is_(None), UserSession.expires_at>datetime.utcnow()).count()
        if controls.get('SESSION-LIMIT') and controls['SESSION-LIMIT'].enabled and active > policy.max_active_sessions:
            findings.append({'control':'SESSION-LIMIT','severity':'medium','subject':u.username,'message':f'{active} active sessions exceed limit {policy.max_active_sessions}.','recommendation':'Revoke stale sessions and review device inventory.'})
        if controls.get('RISK-THRESHOLD') and controls['RISK-THRESHOLD'].enabled and u.risk_score >= policy.risk_threshold:
            findings.append({'control':'RISK-THRESHOLD','severity':'critical','subject':u.username,'message':f'Risk score {u.risk_score} exceeds threshold {policy.risk_threshold}.','recommendation':'Review authentication signals and revoke suspicious sessions.'})
    return findings

@router.get('/overview')
def overview(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    _ensure_controls(db)
    findings=_scan(db)
    controls=db.query(GovernanceControl).all()
    exceptions=db.query(ComplianceException).filter(ComplianceException.status=='approved').count()
    score=max(0,100-len([f for f in findings if f['severity']=='critical'])*15-len([f for f in findings if f['severity']=='high'])*8-len([f for f in findings if f['severity']=='medium'])*3)
    return {'score':score,'status':'compliant' if not findings else 'attention' if score>=70 else 'at-risk','controls':len(controls),'enabled_controls':sum(c.enabled for c in controls),'findings':len(findings),'exceptions':exceptions,'severity_counts':{s:sum(1 for f in findings if f['severity']==s) for s in ['critical','high','medium']}}

@router.get('/controls')
def controls(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    _ensure_controls(db)
    return [{'id':c.id,'code':c.code,'name':c.name,'category':c.category,'description':c.description,'enabled':c.enabled,'severity':c.severity} for c in db.query(GovernanceControl).order_by(GovernanceControl.id).all()]

@router.post('/controls/{control_id}')
def update_control(control_id:int, payload:ControlUpdate, request:Request, db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    c=db.get(GovernanceControl,control_id)
    if not c: raise HTTPException(404,'Control not found')
    c.enabled=payload.enabled
    _event(db,admin.username,'governance_control_changed',f'{c.code} enabled={c.enabled}',request)
    db.commit(); return {'enabled':c.enabled}

@router.get('/scan')
def scan(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    _ensure_controls(db); findings=_scan(db)
    return {'generated_at':datetime.utcnow().isoformat(),'findings':findings}

@router.get('/exceptions')
def exceptions(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    rows=db.query(ComplianceException).order_by(ComplianceException.created_at.desc()).all()
    return [{'id':x.id,'control_code':x.control_code,'subject':x.subject,'reason':x.reason,'owner':x.owner,'status':x.status,'expires_at':x.expires_at.isoformat() if x.expires_at else None,'approved_by':x.approved_by} for x in rows]

@router.post('/exceptions')
def create_exception(payload:ExceptionCreate, request:Request, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    c=db.query(GovernanceControl).filter(GovernanceControl.code==payload.control_code).first()
    if not c: raise HTTPException(404,'Control not found')
    row=ComplianceException(control_code=payload.control_code,subject=payload.subject,reason=payload.reason,owner=user.username,expires_at=datetime.utcnow()+timedelta(days=payload.expires_days))
    db.add(row); _event(db,user.username,'compliance_exception_requested',f'{payload.control_code} for {payload.subject}',request,'warning'); db.commit(); return {'id':row.id,'status':row.status}

@router.post('/exceptions/{exception_id}/approve')
def approve_exception(exception_id:int, request:Request, db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    row=db.get(ComplianceException,exception_id)
    if not row: raise HTTPException(404,'Exception not found')
    row.status='approved'; row.approved_by=admin.username
    _event(db,admin.username,'compliance_exception_approved',f'Exception {row.id} approved',request,'warning'); db.commit(); return {'status':row.status}
