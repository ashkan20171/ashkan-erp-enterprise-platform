from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.security import SecurityEvent, SecurityPolicy
from backend.app.core.security import require_admin, get_current_user

router = APIRouter(prefix='/api/v1/security', tags=['security'])

def policy(db: Session):
    p = db.query(SecurityPolicy).first()
    if not p:
        p = SecurityPolicy(); db.add(p); db.commit(); db.refresh(p)
    return p

def event(db, actor, event_type, severity='info', detail='', ip='unknown'):
    db.add(SecurityEvent(actor=actor,event_type=event_type,severity=severity,detail=detail,ip_address=ip))

@router.get('/overview')
def overview(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    p=policy(db); users=db.query(User).all(); events=db.query(SecurityEvent).order_by(SecurityEvent.created_at.desc()).limit(25).all()
    return {'policy':{'password_min_length':p.password_min_length,'max_failed_attempts':p.max_failed_attempts,'lockout_minutes':p.lockout_minutes,'session_minutes':p.session_minutes,'require_mfa':p.require_mfa},'users':len(users),'locked_users':sum(1 for u in users if u.locked_until and u.locked_until>datetime.utcnow()),'mfa_users':sum(1 for u in users if u.mfa_enabled),'recent_events':[{'id':e.id,'actor':e.actor,'event_type':e.event_type,'severity':e.severity,'ip_address':e.ip_address,'detail':e.detail,'created_at':e.created_at.isoformat()} for e in events]}

@router.post('/policy')
def update_policy(payload: dict, db: Session=Depends(get_db), admin: User=Depends(require_admin)):
    p=policy(db)
    for key in ('password_min_length','max_failed_attempts','lockout_minutes','session_minutes','require_mfa'):
        if key in payload: setattr(p,key,payload[key])
    event(db,admin.username,'security_policy_changed','warning','Security policy updated')
    db.commit(); return {'message':'Security policy updated'}

@router.post('/users/{user_id}/unlock')
def unlock(user_id:int, db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,'User not found')
    u.failed_attempts=0; u.locked_until=None
    event(db,admin.username,'account_unlocked','success',f'User {u.username} unlocked')
    db.commit(); return {'message':'Account unlocked'}

@router.post('/users/{user_id}/mfa')
def toggle_mfa(user_id:int, payload:dict, db:Session=Depends(get_db), admin:User=Depends(require_admin)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,'User not found')
    u.mfa_enabled=bool(payload.get('enabled',False))
    event(db,admin.username,'mfa_changed','warning',f'MFA changed for {u.username}')
    db.commit(); return {'message':'MFA setting updated','enabled':u.mfa_enabled}

@router.get('/me')
def my_security(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    return {'username':user.username,'mfa_enabled':user.mfa_enabled,'last_login_at':user.last_login_at.isoformat() if user.last_login_at else None}
