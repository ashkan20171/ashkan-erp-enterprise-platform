from collections import Counter
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.security import SecurityEvent
from backend.app.models.user import User
from backend.app.models.iam import UserSession
from backend.app.models.threat import ThreatSignal
from backend.app.core.security import get_current_user, require_admin

router = APIRouter(prefix='/api/v1/threat-intelligence', tags=['threat-intelligence'])

SCORES = {
    'account_locked': 35,
    'login_failed': 15,
    'mfa_failed': 20,
    'session_revoked': 10,
    'admin_mfa_changed': 10,
    'password_changed': 5,
}

def _analyse(db: Session):
    since = datetime.utcnow() - timedelta(hours=24)
    events = db.query(SecurityEvent).filter(SecurityEvent.created_at >= since).all()
    by_actor = Counter(e.actor for e in events)
    by_ip = Counter(e.ip_address for e in events)
    signals = []
    for actor, count in by_actor.items():
        actor_events = [e for e in events if e.actor == actor]
        score = min(100, sum(SCORES.get(e.event_type, 5) for e in actor_events))
        failed = sum(1 for e in actor_events if e.event_type in ('login_failed', 'mfa_failed'))
        locked = any(e.event_type == 'account_locked' for e in actor_events)
        if score >= 30 or failed >= 3 or locked:
            severity = 'critical' if score >= 80 or locked else 'high' if score >= 50 else 'medium'
            signals.append({'actor':actor,'risk_score':score,'severity':severity,'events':count,'failed_auth':failed,'locked':locked})
    signals.sort(key=lambda x: x['risk_score'], reverse=True)
    return events, signals, by_ip

@router.get('/overview')
def overview(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    events, signals, by_ip = _analyse(db)
    critical = sum(1 for s in signals if s['severity'] == 'critical')
    high = sum(1 for s in signals if s['severity'] == 'high')
    posture = max(0, 100 - critical * 20 - high * 10 - max(0, len(signals) - critical - high) * 3)
    return {
        'generated_at': datetime.utcnow().isoformat(),
        'posture_score': posture,
        'risk_level': 'critical' if posture < 50 else 'high' if posture < 70 else 'medium' if posture < 90 else 'low',
        'events_24h': len(events), 'signals': len(signals),
        'critical': critical, 'high': high,
        'top_actors': signals[:10],
        'top_ips': [{'ip':ip,'events':count} for ip,count in by_ip.most_common(10)],
        'recommendations': [
            'Review critical actors before taking automated remediation.',
            'Revoke suspicious sessions only after human verification.',
            'Require MFA for privileged accounts.',
        ] if signals else ['No material threat signal detected in the last 24 hours.']
    }

@router.get('/signals')
def signals(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    _, result, _ = _analyse(db)
    return result

@router.get('/events')
def recent_events(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    rows = db.query(SecurityEvent).order_by(SecurityEvent.created_at.desc()).limit(min(limit, 500)).all()
    return [{'id':e.id,'actor':e.actor,'event_type':e.event_type,'severity':e.severity,'ip_address':e.ip_address,'detail':e.detail,'created_at':e.created_at.isoformat()} for e in rows]
