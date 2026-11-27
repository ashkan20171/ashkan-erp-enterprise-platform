from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.audit import AuditLog
from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.services.audit import verify_chain

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])

@router.get("")
def list_audit(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(min(limit, 500)).all()
    return [{"id": r.id, "actor": r.actor, "action": r.action, "module": r.module, "detail": r.detail, "created_at": r.created_at} for r in rows]

@router.get('/integrity')
def integrity(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return verify_chain(db)
