from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.iam import UserSession, PasswordHistory, MfaRecoveryCode
from backend.app.models.security import SecurityEvent, SecurityPolicy
from backend.app.core.security import get_current_user, require_admin, hash_password, verify_password, create_access_token
from backend.app.core.iam import generate_totp_secret, encrypt_secret, decrypt_secret, verify_totp, recovery_codes, random_refresh_token, hash_token
from backend.app.services.audit import record

router = APIRouter(prefix='/api/v1/iam', tags=['iam'])

class MfaVerify(BaseModel):
    code: str = Field(min_length=6, max_length=12)

class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=12)

class SessionRevoke(BaseModel):
    session_id: int

def _policy(db):
    return db.query(SecurityPolicy).first() or SecurityPolicy()

def _event(db, actor, typ, severity='info', detail='', request: Request | None=None):
    db.add(SecurityEvent(actor=actor,event_type=typ,severity=severity,detail=detail,ip_address=request.client.host if request and request.client else 'unknown'))

def _device(request: Request) -> str:
    ua=request.headers.get('user-agent','')
    if 'Windows' in ua: return 'Windows Desktop'
    if 'Macintosh' in ua: return 'macOS Desktop'
    if 'Android' in ua: return 'Android Device'
    if 'iPhone' in ua: return 'iPhone'
    return 'Browser Session'

@router.post('/mfa/setup')
def mfa_setup(request: Request, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    secret=generate_totp_secret(); user.mfa_secret=encrypt_secret(secret); user.mfa_enabled=False
    codes=recovery_codes()
    for code in codes: db.add(MfaRecoveryCode(user_id=user.id, code_hash=hash_password(code)))
    _event(db,user.username,'mfa_setup','warning','MFA secret provisioned',request); db.commit()
    issuer='AshkanERP'; label=f'{issuer}:{user.username}'
    otpauth=f'otpauth://totp/{issuer}:{user.username}?secret={secret}&issuer={issuer}&algorithm=SHA1&digits=6&period=30'
    return {'secret':secret,'otpauth_url':otpauth,'label':label,'recovery_codes':codes}

@router.post('/mfa/verify')
def mfa_verify(payload:MfaVerify, request:Request, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    if not user.mfa_secret: raise HTTPException(400,'MFA setup has not been started')
    if not verify_totp(decrypt_secret(user.mfa_secret), payload.code): raise HTTPException(401,'Invalid MFA code')
    user.mfa_enabled=True; _event(db,user.username,'mfa_enabled','success','MFA activated',request); db.commit(); return {'enabled':True}

@router.post('/password/change')
def change_password(payload:PasswordChange, request:Request, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    policy=_policy(db)
    if len(payload.new_password)<policy.password_min_length: raise HTTPException(400,f'Password must be at least {policy.password_min_length} characters')
    if not verify_password(payload.current_password,user.password_hash): raise HTTPException(401,'Current password is incorrect')
    if verify_password(payload.new_password,user.password_hash): raise HTTPException(400,'New password must be different')
    for old in db.query(PasswordHistory).filter(PasswordHistory.user_id==user.id).order_by(PasswordHistory.created_at.desc()).limit(5):
        if verify_password(payload.new_password,old.password_hash): raise HTTPException(400,'Password was recently used')
    db.add(PasswordHistory(user_id=user.id,password_hash=user.password_hash)); user.password_hash=hash_password(payload.new_password)
    user.password_changed_at=datetime.utcnow(); user.password_expires_at=datetime.utcnow()+timedelta(days=policy.password_expiry_days)
    _event(db,user.username,'password_changed','success','Password changed',request); db.commit(); return {'message':'Password changed'}

@router.get('/sessions')
def sessions(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    rows=db.query(UserSession).filter(UserSession.user_id==user.id).order_by(UserSession.last_seen_at.desc()).all()
    return [{'id':s.id,'device_name':s.device_name,'ip_address':s.ip_address,'created_at':s.created_at.isoformat(),'last_seen_at':s.last_seen_at.isoformat(),'expires_at':s.expires_at.isoformat(),'active':bool(s.active and not s.revoked_at and s.expires_at>datetime.utcnow())} for s in rows]

@router.post('/sessions/revoke')
def revoke_session(payload:SessionRevoke, request:Request, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    s=db.get(UserSession,payload.session_id)
    if not s or s.user_id!=user.id: raise HTTPException(404,'Session not found')
    s.active=False; s.revoked_at=datetime.utcnow(); _event(db,user.username,'session_revoked','warning',f'Session {s.id} revoked',request); db.commit(); return {'message':'Session revoked'}

@router.post('/sessions/revoke-all')
def revoke_all(request:Request, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    now=datetime.utcnow(); count=0
    for s in db.query(UserSession).filter(UserSession.user_id==user.id,UserSession.active==True).all(): s.active=False; s.revoked_at=now; count+=1
    _event(db,user.username,'sessions_revoked','warning',f'{count} sessions revoked',request); db.commit(); return {'revoked':count}

@router.get('/risk')
def risk(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    active=db.query(UserSession).filter(UserSession.user_id==user.id,UserSession.active==True).count()
    score=min(100,(20 if not user.mfa_enabled else 0)+(25 if active>3 else 0)+(25 if user.failed_attempts else 0)+(30 if user.password_expires_at and user.password_expires_at<=datetime.utcnow() else 0))
    user.risk_score=score; db.commit()
    return {'score':score,'level':'critical' if score>=80 else 'high' if score>=60 else 'medium' if score>=30 else 'low','signals':{'mfa_missing':not user.mfa_enabled,'active_sessions':active,'failed_attempts':user.failed_attempts}}


@router.get('/ai-audit')
def ai_security_audit(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    users=db.query(User).all()
    findings=[]; score=100
    for u in users:
        if not u.mfa_enabled:
            findings.append({'severity':'high','user':u.username,'finding':'MFA is not enabled','recommendation':'Enable MFA for this account'}) ; score-=8
        if u.failed_attempts:
            findings.append({'severity':'medium','user':u.username,'finding':f'{u.failed_attempts} failed login attempts','recommendation':'Review authentication events and source IPs'}); score-=4
        if u.risk_score>=70:
            findings.append({'severity':'critical','user':u.username,'finding':f'Risk score is {u.risk_score}','recommendation':'Revoke sessions and verify device identity'}); score-=12
    sessions=db.query(UserSession).filter(UserSession.active==True).count()
    if sessions>15:
        findings.append({'severity':'medium','user':'organization','finding':f'{sessions} active sessions','recommendation':'Review concurrent sessions and session policy'}); score-=5
    return {'health_score':max(0,score),'risk_level':'critical' if score<60 else 'high' if score<75 else 'medium' if score<90 else 'low','findings':findings[:50],'summary':f'AI-style security review analyzed {len(users)} users and {sessions} active sessions. Human approval is required before remediation.'}

@router.get('/admin/users')
def admin_users(db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    users=db.query(User).all()
    return [{'id':u.id,'username':u.username,'full_name':u.full_name,'role':u.role,'active':u.active,'locked':bool(u.locked_until and u.locked_until>datetime.utcnow()),'mfa_enabled':u.mfa_enabled,'risk_score':u.risk_score,'last_login_at':u.last_login_at.isoformat() if u.last_login_at else None} for u in users]

@router.post('/admin/users/{user_id}/mfa')
def admin_mfa(user_id:int, enabled:bool=True, request:Request=None, db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,'User not found')
    u.mfa_enabled=enabled; _event(db,admin.username,'admin_mfa_changed','warning',f'MFA={enabled} for {u.username}',request); db.commit(); return {'enabled':enabled}
