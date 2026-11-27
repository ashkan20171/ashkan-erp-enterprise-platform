from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter(prefix="/api/v1", tags=["platform"])

@router.get("/health")
def health():
    return {"status": "healthy", "service": "ashkanerp-api", "timestamp": datetime.now(timezone.utc).isoformat()}

@router.get("/health/live", include_in_schema=False)
def liveness():
    return {"status":"alive"}

@router.get("/health/ready", include_in_schema=False)
def readiness():
    from backend.app.db.session import SessionLocal
    from sqlalchemy import text
    db=SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        return {"status":"ready"}
    except Exception:
        from fastapi import HTTPException
        raise HTTPException(503,"Database is not ready")
    finally:
        db.close()
