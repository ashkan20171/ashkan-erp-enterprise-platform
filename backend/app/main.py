from contextlib import asynccontextmanager
import ipaddress
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from time import perf_counter
import logging
import asyncio
from backend.app.observability.tracing import trace_id_var, resolve_trace_id
from backend.app.observability.logging_config import configure_logging
from backend.app.observability.metrics import record_request
from backend.app.observability.otel import configure_otel
from backend.app.core.config import settings
from backend.app.db.session import Base, engine, SessionLocal
from backend.app.models import User  # noqa: F401
from backend.app.models.master_data import Customer, Product  # noqa: F401
from backend.app.models.operations import SalesOrder, SalesOrderItem, StockMovement  # noqa: F401
from backend.app.models.procurement_finance import Supplier, PurchaseOrder, PurchaseOrderItem, GoodsReceipt, PurchaseInvoice, SupplierPayment, JournalEntry  # noqa: F401
from backend.app.models.sales_finance import SalesInvoice, CustomerPayment  # noqa: F401
from backend.app.models.accounting_core import Account, FiscalPeriod, Journal, JournalLine  # noqa: F401
from backend.app.models.year_end import YearEndClosing, IdempotencyKey  # noqa: F401
from backend.app.models.security import SecurityEvent, SecurityPolicy  # noqa: F401
from backend.app.models.iam import UserSession, PasswordHistory, MfaRecoveryCode  # noqa: F401
from backend.app.models.governance import GovernanceControl, ComplianceException  # noqa: F401
from backend.app.models.threat import ThreatSignal  # noqa: F401
from backend.app.models.data_governance import DataGovernancePolicy, DataQualityIssue, PrivacyRequest  # noqa: F401
from backend.app.models.reliability import Incident, SLOTarget  # noqa: F401
from backend.app.models.event_bus import OutboxEvent, ProcessedEvent  # noqa: F401
from backend.app.models.ai_serving_reliability import AIServingReliabilityPolicy, AIServingSLO, AIServingIncident, AIServingFailover  # noqa: F401
from backend.app.models.ai_global_traffic import AIGlobalRegion, AIGlobalTrafficPolicy, AIGlobalTrafficEvent  # noqa: F401
from backend.app.models.ai_global_load_balancing import AIGlobalLBPolicy, AIGlobalRoutingDecision  # noqa: F401
from backend.app.models import ai_edge_gateway  # noqa: F401
from backend.app.models import ai_edge_optimization  # noqa: F401
from backend.app.models import ai_autonomous_traffic  # noqa: F401
from backend.app.models.workflow import WorkflowRule, WorkflowExecution  # noqa: F401
from backend.app.models.process_orchestration import ProcessDefinition, ProcessStage, ProcessInstance, ProcessApproval  # noqa: F401
from backend.app.core.security import hash_password
from backend.app.api import auth, health, users, ai, audit, realtime, master_data, operations, procurement_finance, sales_finance, accounting_core, year_end, security, iam, governance, threat, data_governance, reliability, observability, backup, gateway, event_bus, workflow_automation, process_orchestration, ai_autonomy, ai_governance, ai_risk, ai_lifecycle, ai_mlops, ai_experiments, ai_serving, ai_serving_reliability, ai_global_traffic, ai_global_load_balancing, ai_edge_gateway, ai_edge_optimization, ai_autonomous_traffic, ai_self_healing, ai_resilience, disaster_recovery_orchestrator

def _ensure_phase31_columns():
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    additions = {
        "users": [("mfa_secret", "VARCHAR(255)"), ("password_changed_at", "DATETIME"), ("password_expires_at", "DATETIME"), ("risk_score", "INTEGER DEFAULT 0")],
        "security_policy": [("password_expiry_days", "INTEGER DEFAULT 90"), ("max_active_sessions", "INTEGER DEFAULT 5"), ("risk_threshold", "INTEGER DEFAULT 70")],
    }
    with engine.begin() as conn:
        for table, cols in additions.items():
            if table not in inspector.get_table_names():
                continue
            existing={c["name"] for c in inspector.get_columns(table)}
            for name, definition in cols:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {definition}"))


def _ensure_phase33_audit_chain():
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    if 'audit_logs' not in inspector.get_table_names():
        return
    existing={c['name'] for c in inspector.get_columns('audit_logs')}
    with engine.begin() as conn:
        if 'prev_hash' not in existing: conn.execute(text("ALTER TABLE audit_logs ADD COLUMN prev_hash VARCHAR(64)"))
        if 'record_hash' not in existing: conn.execute(text("ALTER TABLE audit_logs ADD COLUMN record_hash VARCHAR(64)"))
    db = SessionLocal()
    try:
        from backend.app.models.audit import AuditLog
        from hashlib import sha256
        rows=db.query(AuditLog).order_by(AuditLog.id.asc()).all(); prev=''
        for item in rows:
            if item.record_hash: prev=item.record_hash; continue
            item.prev_hash=prev
            payload='|'.join([item.actor,item.action,item.module,item.detail or '',item.created_at.isoformat(),prev])
            item.record_hash=sha256(payload.encode('utf-8')).hexdigest(); prev=item.record_hash
        db.commit()
    finally: db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_stop = asyncio.Event()
    Base.metadata.create_all(bind=engine)
    _ensure_phase31_columns()
    _ensure_phase33_audit_chain()
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(username="admin", full_name="Ashkan Admin", password_hash=hash_password("admin123"), role="admin"))
            db.add(User(username="manager", full_name="ERP Manager", password_hash=hash_password("manager123"), role="manager"))
            db.add(User(username="operator", full_name="Operations User", password_hash=hash_password("operator123"), role="operator"))
            db.commit()
        from backend.app.models.master_data import Customer, Product
        if db.query(Customer).count() == 0:
            db.add_all([
                Customer(code="CUS-1001", name="شرکت آریا فناوری", email="sales@arya.local", phone="021-88001122", credit_limit=500000000),
                Customer(code="CUS-1002", name="پارس تجهیز", email="info@parstajhiz.local", phone="021-66002233", credit_limit=250000000),
            ])
        if db.query(Product).count() == 0:
            db.add_all([
                Product(sku="LAP-1401", name="Laptop Pro 14", category="IT", unit="دستگاه", price=850000000, stock=18, min_stock=8),
                Product(sku="MON-2701", name="مانیتور 27 اینچ 4K", category="IT", unit="دستگاه", price=320000000, stock=6, min_stock=10),
                Product(sku="SSD-1001", name="NVMe SSD 1TB", category="Storage", unit="عدد", price=95000000, stock=32, min_stock=12),
            ])
        if db.query(Supplier).count() == 0:
            db.add_all([
                Supplier(code="SUP-001", name="پارس تجهیز شرق", phone="021-44581230", credit_limit=800000000),
                Supplier(code="SUP-002", name="آریا مواد اولیه", phone="021-88342010", credit_limit=500000000),
                Supplier(code="SUP-003", name="فناوران شبکه نوین", phone="026-33112290", credit_limit=300000000),
            ])
        if db.query(FiscalPeriod).count() == 0:
            db.add(FiscalPeriod(code='FY-1405', name='سال مالی ۱۴۰۵', start_date='1405/01/01', end_date='1405/12/29', status='open'))
        if db.query(Account).count() == 0:
            db.add_all([
                Account(code='1100', name='صندوق و نقد', account_type='asset', normal_balance='debit'),
                Account(code='1110', name='بانک', account_type='asset', normal_balance='debit'),
                Account(code='1200', name='حساب‌های دریافتنی', account_type='asset', normal_balance='debit'),
                Account(code='1300', name='موجودی کالا', account_type='asset', normal_balance='debit'),
                Account(code='2100', name='حساب‌های پرداختنی', account_type='liability', normal_balance='credit'),
                Account(code='3100', name='سرمایه', account_type='equity', normal_balance='credit'),
                Account(code='4100', name='درآمد فروش', account_type='revenue', normal_balance='credit'),
                Account(code='5100', name='بهای تمام‌شده کالا', account_type='expense', normal_balance='debit'),
                Account(code='5200', name='هزینه‌های عملیاتی', account_type='expense', normal_balance='debit'),
                Account(code='3200', name='سود و زیان انباشته', account_type='equity', normal_balance='credit'),
            ])
        db.commit()
    finally:
        db.close()
    from backend.app.services.event_bus import worker_loop
    worker_task = asyncio.create_task(worker_loop(worker_stop)) if settings.event_worker_enabled else None
    yield
    worker_stop.set()
    if worker_task:
        worker_task.cancel()
        try: await worker_task
        except asyncio.CancelledError: pass
    from backend.app.services.event_bus import event_bus
    await event_bus.close()

configure_logging()
logger = logging.getLogger("ashkanerp.http")
app = FastAPI(title=settings.app_name, version="0.73.0", lifespan=lifespan)
otel_state = configure_otel(app)
class ApiGatewayMiddleware(BaseHTTPMiddleware):
    """Lightweight edge policy enforcement; Redis can replace process-local state in HA deployments."""
    async def dispatch(self, request: Request, call_next):
        from backend.app.services.api_gateway import gateway_state
        path = request.url.path
        if path in {"/", "/docs", "/openapi.json", "/redoc", "/api/v1/health", "/api/v1/health/live", "/api/v1/health/ready", "/metrics"}:
            return await call_next(request)
        ip = request.client.host if request.client else "unknown"
        ok, remaining, distributed = await __import__("backend.app.services.api_gateway", fromlist=["redis_store"]).redis_store.allow("rate", ip, 300, 60)
        if not distributed:
            ok, remaining = gateway_state.allow_rate(f"edge:{ip}", 300, 60)
        if not ok:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail":"Rate limit exceeded","code":"RATE_LIMITED"}, status_code=429, headers={"Retry-After":"60","X-RateLimit-Limit":"300","X-RateLimit-Remaining":"0"})
        qok, qremaining, qdistributed = await __import__("backend.app.services.api_gateway", fromlist=["redis_store"]).redis_store.allow("quota", ip, 10000, 3600)
        if not qdistributed:
            qok, qremaining = gateway_state.allow_quota(f"edge-quota:{ip}", 10000, 3600)
        if not qok:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail":"Hourly API quota exceeded","code":"QUOTA_EXCEEDED"}, status_code=429, headers={"Retry-After":"3600"})
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = "300"
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-Gateway"] = "AshkanERP"
        if response.status_code >= 500:
            gateway_state.counters["5xx"] += 1
        return response


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        started = perf_counter()
        status = 500
        trace_id = resolve_trace_id(request.headers.get("traceparent", "").split("-")[1] if request.headers.get("traceparent", "").count("-") == 3 else request.headers.get("x-request-id"))
        token = trace_id_var.set(trace_id)
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = trace_id
            return response
        except Exception:
            logger.exception("Unhandled request exception", extra={"path": request.url.path})
            raise
        finally:
            elapsed = (perf_counter()-started)*1000
            route_obj = request.scope.get("route")
            route_label = getattr(route_obj, "path", request.url.path)
            record_request(request.method, route_label, status, elapsed, trace_id)
            if request.url.path not in ("/metrics",) and not request.url.path.startswith("/api/v1/observability"):
                logger.info("HTTP request completed", extra={"method": request.method, "path": request.url.path, "status": status, "duration_ms": round(elapsed, 2)})
            trace_id_var.reset(token)

app.add_middleware(ApiGatewayMiddleware)
app.add_middleware(ObservabilityMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(ai.router)
app.include_router(audit.router)
app.include_router(realtime.router)
app.include_router(master_data.router)
app.include_router(operations.router)
app.include_router(procurement_finance.router)
app.include_router(sales_finance.router)
app.include_router(accounting_core.router)
from backend.app.api import financial_statements
app.include_router(financial_statements.router)
app.include_router(year_end.router)
app.include_router(security.router)
app.include_router(iam.router)
app.include_router(governance.router)
app.include_router(threat.router)
app.include_router(data_governance.router)
app.include_router(reliability.router)
app.include_router(observability.router)
app.include_router(backup.router)
app.include_router(gateway.router)
app.include_router(event_bus.router)
app.include_router(workflow_automation.router)
app.include_router(process_orchestration.router)
from backend.app.api import bpm_intelligence_advanced
app.include_router(bpm_intelligence_advanced.router)
from backend.app.api import bpm_optimization
app.include_router(bpm_optimization.router)
from backend.app.models import ai_autonomy
from backend.app.models import ai_governance
from backend.app.models import ai_lifecycle  # noqa: F401
from backend.app.models import ai_mlops  # noqa: F401
from backend.app.models import ai_experiments  # noqa: F401
from app.api import ai_autonomy
from app.api import ai_governance
from app.api import ai_lifecycle
from app.api import ai_mlops
from app.api import ai_experiments
from app.api import ai_serving
from backend.app.models import bpm_intelligence  # noqa: F401
from backend.app.models import process_mining  # noqa: F401
from backend.app.models import ai_operations  # noqa: F401
from backend.app.api import ai_operations
app.include_router(ai_operations.router)


@app.get("/")
def root():
    return {"name": settings.app_name, "version": "0.73.0", "docs": "/docs"}


@app.get("/metrics", include_in_schema=False)
def metrics_endpoint(request: Request):
    from fastapi.responses import PlainTextResponse
    host = request.client.host if request.client else ""
    try:
        address = ipaddress.ip_address(host)
        if not (address.is_private or address.is_loopback):
            return PlainTextResponse("metrics endpoint is restricted to private networks\n", status_code=403)
    except ValueError:
        return PlainTextResponse("metrics endpoint is restricted to private networks\n", status_code=403)
    from backend.app.observability.metrics import prometheus_payload
    payload, content_type = prometheus_payload()
    if payload is None:
        return PlainTextResponse("prometheus-client is not installed\n", status_code=503)
    return PlainTextResponse(payload.decode("utf-8"), media_type=content_type)

app.include_router(ai_autonomy.router)
app.include_router(ai_governance.router)
app.include_router(ai_risk.router)
app.include_router(ai_lifecycle.router)
app.include_router(ai_mlops.router)
app.include_router(ai_experiments.router)
app.include_router(ai_serving.router)
app.include_router(ai_serving_reliability.router)
app.include_router(ai_global_traffic.router)
app.include_router(ai_global_load_balancing.router)
app.include_router(ai_edge_gateway.router)
app.include_router(ai_edge_optimization.router)
app.include_router(ai_autonomous_traffic.router)
app.include_router(ai_self_healing.router)
app.include_router(ai_resilience.router)

app.include_router(disaster_recovery_orchestrator.router)

from backend.app.models import dr_intelligence  # noqa: F401
from backend.app.api import dr_intelligence
app.include_router(dr_intelligence.router)

from backend.app.models import dr_runbook  # noqa: F401
from backend.app.api import dr_runbooks
app.include_router(dr_runbooks.router)

from backend.app.models import dr_execution  # noqa: F401
from backend.app.api import dr_execution as dr_execution_api
app.include_router(dr_execution_api.router)
