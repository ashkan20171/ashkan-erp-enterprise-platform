from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.services.api_gateway import gateway_state

router = APIRouter(prefix='/api/v1/gateway', tags=['api-gateway'])

def _rate_for(user: User | None):
    if not user: return 60
    if user.role == 'admin': return 1000
    if user.role == 'manager': return 500
    return 300

@router.get('/overview')
def overview(user: User = Depends(get_current_user)):
    data = gateway_state.snapshot()
    data['checked_at'] = datetime.now(timezone.utc).isoformat()
    data['redis'] = {'mode': 'distributed-ready', 'configured': True, 'note': 'State is process-local until Redis adapter is enabled.'}
    data['authentication'] = {'required': True, 'scheme': 'Bearer JWT', 'service_identity': 'foundation-ready'}
    data['current_policy'] = {'role': user.role, 'requests_per_minute': _rate_for(user)}
    return data

@router.get('/services')
def services(user: User = Depends(get_current_user)):
    return gateway_state.snapshot()['services']

@router.get('/policies')
def policies(user: User = Depends(get_current_user)):
    return gateway_state.snapshot()['policies']

@router.post('/test')
def test_gateway(request: Request, user: User = Depends(get_current_user)):
    limit = _rate_for(user)
    ip = request.client.host if request.client else 'unknown'
    ok, remaining = gateway_state.allow_rate(f'test:{user.id}:{ip}', limit)
    if not ok:
        raise HTTPException(429, 'Rate limit exceeded')
    qok, qremaining = gateway_state.allow_quota(f'quota:{user.id}', gateway_state.snapshot()['policies']['hourly_quota'])
    if not qok:
        raise HTTPException(429, 'Hourly API quota exceeded')
    gateway_state.counters['requests'] += 1
    return {'accepted': True, 'remaining_per_minute': remaining, 'remaining_hourly_quota': qremaining, 'trace': request.headers.get('x-request-id')}

@router.post('/services/{service}/circuit/reset', dependencies=[Depends(require_admin)])
def reset_circuit(service: str):
    if service not in gateway_state.services:
        raise HTTPException(404, 'Service not found')
    gateway_state.record_success(service)
    return {'service': service, 'circuit': 'closed'}
