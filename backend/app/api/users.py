from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.core.security import require_admin, hash_password
from backend.app.services.audit import record

router = APIRouter(prefix="/api/v1/users", tags=["users"])

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=8)
    role: str = "operator"

@router.get("")
def list_users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return [{"id": u.id, "username": u.username, "full_name": u.full_name, "role": u.role, "active": u.active} for u in db.query(User).all()]

@router.post("")
def create_user(payload: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if db.query(User).filter(User.username == payload.username.lower()).first():
        raise HTTPException(status_code=409, detail="Username already exists")
    user = User(username=payload.username.lower(), full_name=payload.full_name, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user); db.commit(); db.refresh(user)
    record(db, admin.username, "create_user", "users", f"Created {user.username}")
    return {"id": user.id, "username": user.username, "role": user.role}
