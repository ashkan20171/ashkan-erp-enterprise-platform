# AshkanERP — Phase 73

Enterprise ERP platform with Persian-first bilingual experience. This package includes all project phases through Phase 73.

## Phase 73 — Recovery Execution Orchestration
Controlled, dependency-aware disaster-recovery execution in isolated Staging, with administrator approval, PostgreSQL/SQLite staging restore integration, read-only Redis/HTTP health checks, failure gates, emergency abort, and execution ledger.

## Quick start (Windows)
```powershell
cd backend
python -m pip install -r requirements.txt
alembic upgrade head
$env:DR_STAGING_ENABLED="true"
$env:DR_STAGING_ROOT="E:\AshkanERP\dr-staging"
uvicorn app.main:app --reload
```
In a second terminal from the repository root:
```powershell
npm install
ng serve
```

Production restore is not supported. Configure only dedicated Staging targets. See `PHASE-73.md` and `README-PHASE73.md`.
"# ashkan-erp-enterprise-platform" 
