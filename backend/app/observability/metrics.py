from collections import deque
from datetime import datetime, timezone
from threading import Lock
from time import perf_counter

_lock = Lock()
_started_at = datetime.now(timezone.utc)
_requests = 0
_errors = 0
_total_ms = 0.0
_recent = deque(maxlen=2000)

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
    HTTP_REQUESTS = Counter('ashkanerp_http_requests_total', 'Total HTTP requests', ['method', 'route', 'status_class'])
    HTTP_DURATION = Histogram('ashkanerp_http_request_duration_seconds', 'HTTP request duration', ['method', 'route'], buckets=(.005,.01,.025,.05,.1,.25,.5,1,1.5,2.5,5,10))
    APP_UP = Gauge('ashkanerp_application_up', 'Application process health')
    APP_UP.set(1)
    PROMETHEUS_AVAILABLE = True
except ImportError:
    HTTP_REQUESTS = HTTP_DURATION = APP_UP = None
    PROMETHEUS_AVAILABLE = False


def record_request(method: str, path: str, status: int, duration_ms: float, trace_id: str | None = None) -> None:
    global _requests, _errors, _total_ms
    if path.startswith('/api/v1/observability') or path in ('/metrics',):
        return
    with _lock:
        _requests += 1
        _errors += int(status >= 500)
        _total_ms += duration_ms
        _recent.append({'method': method, 'path': path, 'status': status,
                        'duration_ms': round(duration_ms, 2), 'trace_id': trace_id,
                        'timestamp': datetime.now(timezone.utc).isoformat()})
    if PROMETHEUS_AVAILABLE:
        route = path if path.startswith('/') and len(path) < 120 else '/unmatched'
        HTTP_REQUESTS.labels(method=method, route=route, status_class=f'{status // 100}xx').inc()
        HTTP_DURATION.labels(method=method, route=route).observe(max(duration_ms, 0) / 1000)


def snapshot() -> dict:
    with _lock:
        rows = list(_recent)
        count, errors, total = _requests, _errors, _total_ms
    durations = sorted(x['duration_ms'] for x in rows)
    p95 = durations[min(len(durations)-1, int(len(durations)*0.95))] if durations else 0
    return {
        'status': 'degraded' if (count and errors / count >= 0.05) or p95 > 1500 else 'healthy',
        'uptime_seconds': int((datetime.now(timezone.utc)-_started_at).total_seconds()),
        'started_at': _started_at.isoformat(), 'requests_total': count,
        'errors_total': errors, 'error_rate_percent': round(errors/count*100, 2) if count else 0,
        'average_response_ms': round(total/count, 2) if count else 0,
        'p95_response_ms': round(p95, 2), 'recent_requests': rows[-30:],
        'slow_requests': [x for x in rows if x['duration_ms'] >= 1000][-20:],
        'metrics_backend': 'prometheus' if PROMETHEUS_AVAILABLE else 'in-memory-fallback',
    }


def prometheus_payload():
    if not PROMETHEUS_AVAILABLE:
        return None, None
    return generate_latest(), CONTENT_TYPE_LATEST
