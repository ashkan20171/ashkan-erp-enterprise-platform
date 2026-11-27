from hashlib import sha256
from sqlalchemy.orm import Session
from backend.app.models.audit import AuditLog

def _payload(item: AuditLog, prev_hash: str) -> str:
    return '|'.join([item.actor, item.action, item.module, item.detail or '', item.created_at.isoformat(), prev_hash])

def record(db: Session, actor: str, action: str, module: str, detail: str = ""):
    last = db.query(AuditLog).order_by(AuditLog.id.desc()).first()
    prev = last.record_hash or '' if last else ''
    item = AuditLog(actor=actor, action=action, module=module, detail=detail, prev_hash=prev)
    db.add(item); db.flush()
    item.record_hash = sha256(_payload(item, prev).encode('utf-8')).hexdigest()
    db.commit()
    return item

def verify_chain(db: Session):
    rows = db.query(AuditLog).order_by(AuditLog.id.asc()).all()
    prev = ''
    broken = []
    for item in rows:
        if not item.record_hash:
            broken.append(item.id); continue
        expected = sha256(_payload(item, item.prev_hash or '').encode('utf-8')).hexdigest()
        if item.prev_hash != prev or item.record_hash != expected:
            broken.append(item.id)
        prev = item.record_hash
    return {'valid': not broken, 'records': len(rows), 'broken_ids': broken, 'checked_at': __import__('datetime').datetime.utcnow().isoformat()}
