from __future__ import annotations
import asyncio, json, uuid
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.models.event_bus import OutboxEvent, ProcessedEvent

try:
    import redis.asyncio as redis
except Exception:
    redis = None

STREAM = 'ashkanerp:events'
GROUP = 'ashkanerp-workers'

class EventBus:
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True) if redis else None

    async def ensure_group(self):
        if not self.client: return False
        try:
            await self.client.xgroup_create(STREAM, GROUP, id='0', mkstream=True)
        except Exception as exc:
            if 'BUSYGROUP' not in str(exc):
                return False
        return True

    async def publish(self, event: dict[str, Any]) -> str:
        if not self.client:
            raise RuntimeError('Redis is not available')
        data = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v) for k, v in event.items()}
        return await self.client.xadd(STREAM, data, maxlen=100000, approximate=True)

    async def close(self):
        if self.client: await self.client.aclose()

event_bus = EventBus()

def enqueue(db: Session, event_type: str, aggregate_type: str, aggregate_id: str, payload: dict[str, Any], event_id: str | None = None) -> OutboxEvent:
    item = OutboxEvent(event_id=event_id or uuid.uuid4().hex, event_type=event_type, aggregate_type=aggregate_type, aggregate_id=str(aggregate_id), payload=json.dumps(payload, ensure_ascii=False, default=str))
    db.add(item); db.commit(); db.refresh(item)
    return item

def snapshot(db: Session) -> dict[str, Any]:
    return {
        'pending': db.query(func.count(OutboxEvent.id)).filter(OutboxEvent.status == 'pending').scalar() or 0,
        'published': db.query(func.count(OutboxEvent.id)).filter(OutboxEvent.status == 'published').scalar() or 0,
        'failed': db.query(func.count(OutboxEvent.id)).filter(OutboxEvent.status == 'failed').scalar() or 0,
        'processed': db.query(func.count(ProcessedEvent.id)).scalar() or 0,
        'stream': STREAM, 'consumer_group': GROUP,
    }

async def dispatch_outbox_once(limit: int = 50) -> int:
    from backend.app.db.session import SessionLocal
    db = SessionLocal(); count = 0
    try:
        rows = db.query(OutboxEvent).filter(OutboxEvent.status.in_(['pending','failed'])).order_by(OutboxEvent.id.asc()).limit(limit).all()
        for row in rows:
            try:
                await event_bus.publish({'event_id': row.event_id, 'event_type': row.event_type, 'aggregate_type': row.aggregate_type, 'aggregate_id': row.aggregate_id, 'payload': row.payload, 'created_at': row.created_at.isoformat()})
                row.status='published'; row.published_at=datetime.now(timezone.utc); row.attempts += 1; row.last_error=None; count += 1
            except Exception as exc:
                row.status='failed'; row.attempts += 1; row.last_error=str(exc)[:1000]
        db.commit()
    finally: db.close()
    return count

async def worker_loop(stop_event: asyncio.Event):
    if not await event_bus.ensure_group(): return
    consumer = f'worker-{uuid.uuid4().hex[:10]}'
    while not stop_event.is_set():
        try:
            await dispatch_outbox_once()
            messages = await event_bus.client.xreadgroup(GROUP, consumer, streams={STREAM:'>'}, count=20, block=1000)
            for _, entries in messages:
                for message_id, fields in entries:
                    event_id = fields.get('event_id', message_id)
                    from backend.app.db.session import SessionLocal
                    db=SessionLocal()
                    try:
                        if not db.query(ProcessedEvent).filter_by(event_id=event_id).first():
                            event = {
                                'event_id': event_id,
                                'event_type': fields.get('event_type', 'unknown'),
                                'aggregate_type': fields.get('aggregate_type', ''),
                                'aggregate_id': fields.get('aggregate_id', ''),
                            }
                            try:
                                event['payload'] = json.loads(fields.get('payload', '{}'))
                            except Exception:
                                event['payload'] = {}
                            db.add(ProcessedEvent(event_id=event_id, consumer=consumer, event_type=event['event_type']))
                            db.commit()
                            from backend.app.services.workflow import execute_event_rules
                            execute_event_rules(db, event)
                            from backend.app.services.process_orchestration import ProcessOrchestrator
                            ProcessOrchestrator.start_for_event(db, event)
                        else:
                            db.rollback()
                        from backend.app.services.process_orchestration import ProcessOrchestrator
                        ProcessOrchestrator.advance_timers(db)
                    finally: db.close()
                    await event_bus.client.xack(STREAM, GROUP, message_id)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(2)
