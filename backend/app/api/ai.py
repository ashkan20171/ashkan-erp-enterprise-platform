from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.core.security import get_current_user
from backend.app.schemas.ai import AiAskRequest, AiAskResponse
from backend.app.services.ai import get_ai_provider
from backend.app.services.audit import record

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])

@router.post("/ask", response_model=AiAskResponse)
async def ask(payload: AiAskRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    provider = get_ai_provider()
    answer = await provider.ask(payload.question)
    record(db, user.username, "ai_ask", "ai", payload.question[:500])
    return AiAskResponse(answer=answer, provider=provider.name, requires_approval=False)
