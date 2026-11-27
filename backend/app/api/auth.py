from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.iam import UserSession
from backend.app.models.security import SecurityPolicy, SecurityEvent
from backend.app.schemas.auth import LoginRequest, TokenResponse, MeResponse, RefreshRequest, MfaLoginRequest
from backend.app.core.security import verify_password, create_access_token, get_current_user, hash_password
from backend.app.core.iam import random_refresh_token, hash_token, decrypt_secret, verify_totp
from backend.app.services.audit import record
import jwt
from backend.app.core.config import settings

router = APIRouter(prefix='/api/v1/auth', tags=['auth'])

def _policy(db):
    p=db.query(SecurityPolicy).first()
    if not p: p=SecurityPolicy(); db.add(p); db.flush()
    return p

def _new_session(db,user,request,policy):
    refresh=random_refresh_token(); now=datetime.utcnow()
    session=UserSession(user_id=user.id,refresh_token_hash=hash_token(refresh),device_name='Web Browser',user_agent=request.headers.get('user-agent',''),ip_address=request.client.host if request.client else 'unknown',created_at=now,last_seen_at=now,expires_at=now+timedelta(days=30))
    db.add(session); db.flush()
    active=db.query(UserSession).filter(UserSession.user_id==user.id,UserSession.active==True).order_by(UserSession.last_seen_at.desc()).all()
    for old in active[policy.max_active_sessions:]: old.active=False; old.revoked_at=now
    return session,refresh

def _tokens(db,user,request,policy):
    session,refresh=_new_session(db,user,request,policy)
    access=create_access_token(user,session.id,policy.session_minutes)
    return access,refresh

@router.post('/login', response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    username=payload.username.strip().lower(); user=db.query(User).filter(User.username==username).first(); policy=_policy(db); now=datetime.utcnow()
    if user and user.locked_until and user.locked_until>now: raise HTTPException(423,'حساب کاربری موقتاً قفل شده است')
    if not user or not user.active or not verify_password(payload.password,user.password_hash):
        if user:
            user.failed_attempts+=1
            if user.failed_attempts>=policy.max_failed_attempts:
                user.locked_until=now+timedelta(minutes=policy.lockout_minutes); db.add(SecurityEvent(actor=username,event_type='account_locked',severity='critical',detail='Too many failed login attempts',ip_address=request.client.host if request.client else 'unknown'))
            db.commit()
        raise HTTPException(401,'نام کاربری یا رمز عبور نادرست است')
    if (user.mfa_enabled or policy.require_mfa):
        challenge=jwt.encode({'sub':str(user.id),'purpose':'mfa','exp':datetime.now(timezone.utc)+timedelta(minutes=5)},settings.secret_key,algorithm='HS256')
        return TokenResponse(mfa_required=True,mfa_token=challenge)
    user.failed_attempts=0; user.locked_until=None; user.last_login_at=now
    if not user.password_changed_at:
        user.password_changed_at=now; user.password_expires_at=now+timedelta(days=policy.password_expiry_days)
    access,refresh=_tokens(db,user,request,policy); record(db,user.username,'login','security','Successful login'); db.commit()
    return TokenResponse(access_token=access,refresh_token=refresh,expires_in=policy.session_minutes*60)

@router.post('/mfa-login', response_model=TokenResponse)
def mfa_login(payload:MfaLoginRequest, request:Request, db:Session=Depends(get_db)):
    try:
        claims=jwt.decode(payload.mfa_token,settings.secret_key,algorithms=['HS256'])
        if claims.get('purpose')!='mfa': raise ValueError()
        user=db.get(User,int(claims['sub']))
    except Exception: user=None
    if not user or not user.active or not user.mfa_secret: raise HTTPException(401,'Invalid MFA challenge')
    if not verify_totp(decrypt_secret(user.mfa_secret),payload.code): raise HTTPException(401,'Invalid MFA code')
    policy=_policy(db); now=datetime.utcnow(); user.failed_attempts=0; user.locked_until=None; user.last_login_at=now
    if not user.password_changed_at: user.password_changed_at=now; user.password_expires_at=now+timedelta(days=policy.password_expiry_days)
    access,refresh=_tokens(db,user,request,policy); record(db,user.username,'mfa_login','security','MFA login successful'); db.commit()
    return TokenResponse(access_token=access,refresh_token=refresh,expires_in=policy.session_minutes*60)

@router.post('/refresh', response_model=TokenResponse)
def refresh(payload:RefreshRequest, request:Request, db:Session=Depends(get_db)):
    s=db.query(UserSession).filter(UserSession.refresh_token_hash==hash_token(payload.refresh_token)).first()
    if not s or not s.active or s.revoked_at or s.expires_at<=datetime.utcnow(): raise HTTPException(401,'Refresh token expired or revoked')
    user=db.get(User,s.user_id)
    if not user or not user.active: raise HTTPException(401,'User inactive')
    policy=_policy(db); s.active=False; s.revoked_at=datetime.utcnow(); access,new_refresh=_tokens(db,user,request,policy); db.commit()
    return TokenResponse(access_token=access,refresh_token=new_refresh,expires_in=policy.session_minutes*60)

@router.post('/logout')
def logout(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    # Access-token session is located by JWT in get_current_user only; revoke all is safest for explicit logout.
    for s in db.query(UserSession).filter(UserSession.user_id==user.id,UserSession.active==True).all(): s.active=False; s.revoked_at=datetime.utcnow()
    db.commit(); return {'message':'Logged out'}

@router.get('/me', response_model=MeResponse)
def me(user: User = Depends(get_current_user)):
    return MeResponse(id=user.id,username=user.username,full_name=user.full_name,role=user.role)
