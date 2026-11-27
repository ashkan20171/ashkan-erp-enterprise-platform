from fastapi import APIRouter, Depends, HTTPException
from backend.app.core.security import require_admin
from backend.app.models.user import User
from backend.app.services.backup import BackupService
from backend.app.core.config import settings
from backend.app.core.config import settings
from datetime import datetime, timezone

router=APIRouter(prefix="/api/v1/backup", tags=["backup-disaster-recovery"])
svc=BackupService()

@router.get("/overview")
def overview(user:User=Depends(require_admin)):
    return {"backup_dir":str(svc.dir),"retention_days":settings.backup_retention_days,"backups":svc.list_backups(),"tracing":{"enabled":settings.otel_enabled,"service_name":settings.otel_service_name,"exporter":"otlp-http" if settings.otel_exporter_otlp_endpoint else ("console" if settings.otel_enabled else "disabled") },"checked_at":datetime.now(timezone.utc).isoformat()}

@router.post("/create")
def create(user:User=Depends(require_admin)):
    try: return svc.create()
    except Exception as exc: raise HTTPException(500,str(exc))

@router.post("/cleanup")
def cleanup(user:User=Depends(require_admin)):
    return {"removed":svc.cleanup()}
