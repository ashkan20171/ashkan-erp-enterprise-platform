# AshkanERP Backend — Phase 22

Enterprise-ready FastAPI backend foundation for AshkanERP.

## Features
- JWT authentication
- Argon2 password hashing
- Role-aware admin authorization
- PostgreSQL-ready SQLAlchemy persistence (SQLite is the default for local development)
- Audit trail
- AI Provider abstraction (Local / OpenAI adapter)
- CORS configuration
- Health endpoint
- OpenAPI / Swagger docs

## Run on Windows
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://127.0.0.1:8000/docs
Health: http://127.0.0.1:8000/api/v1/health

Default development users:
- admin / admin123
- manager / manager123
- operator / operator123

Change these credentials before any non-development use.
