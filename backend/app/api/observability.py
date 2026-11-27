from datetime import datetime, timezone
from time import perf_counter
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.core.security import get_current_user, require_admin
from backend.app.observability.metrics import snapshot
from backend.app.core.config import settings

router = APIRouter(prefix='/api/v1/observability', tags=['observability'])

@router.get('/overview')
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    metrics = snapshot()
    started = perf_counter()
    db.execute(text('SELECT 1'))
    db_ms = round((perf_counter()-started)*1000, 2)
    database = {'status': 'healthy' if db_ms < 500 else 'degraded', 'response_ms': db_ms, 'checked_at': datetime.now(timezone.utc).isoformat()}
    alerts = []
    if metrics['error_rate_percent'] >= 5:
        alerts.append({'severity':'critical','title':'نرخ خطای API بالاست','detail':f"نرخ خطا {metrics['error_rate_percent']} درصد است"})
    if metrics['p95_response_ms'] >= 1500:
        alerts.append({'severity':'high','title':'پاسخ‌دهی API کند شده است','detail':f"P95 برابر {metrics['p95_response_ms']} میلی‌ثانیه است"})
    if database['status'] != 'healthy':
        alerts.append({'severity':'critical','title':'پاسخ دیتابیس کند است','detail':f"زمان بررسی دیتابیس {db_ms} میلی‌ثانیه است"})
    return {'application':metrics,'database':database,'alerts':alerts,'tracing':{'enabled':settings.otel_enabled,'service_name':settings.otel_service_name,'exporter': 'otlp-http' if settings.otel_exporter_otlp_endpoint else ('console' if settings.otel_enabled else 'disabled')},'checked_at':datetime.now(timezone.utc).isoformat()}

@router.get('/requests')
def requests(user: User = Depends(get_current_user)):
    return snapshot()['recent_requests']

@router.get('/prometheus', dependencies=[Depends(require_admin)])
def prometheus_metrics():
    m=snapshot()
    lines=[f"ashkanerp_http_requests_total {m['requests_total']}",f"ashkanerp_http_errors_total {m['errors_total']}",f"ashkanerp_http_error_rate_percent {m['error_rate_percent']}",f"ashkanerp_http_response_average_ms {m['average_response_ms']}",f"ashkanerp_http_response_p95_ms {m['p95_response_ms']}",f"ashkanerp_process_uptime_seconds {m['uptime_seconds']}"]
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse('\n'.join(lines)+'\n',media_type='text/plain; version=0.0.4')
