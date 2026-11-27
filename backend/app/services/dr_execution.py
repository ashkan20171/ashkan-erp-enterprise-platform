from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import time
from backend.app.models.dr_runbook import DRRecoveryRunbook
from backend.app.models.dr_execution import DRExecution, DRExecutionStep
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryRun
from backend.app.services.dr_staging_adapters import DRStagingAdapters, CONFIRMATION

EXECUTION_CONFIRMATION = 'EXECUTE_STAGING_RECOVERY'

class DRExecutionService:
    @staticmethod
    def _actor(user):
        if isinstance(user, dict): return str(user.get('username') or user.get('email') or 'admin')
        return str(getattr(user, 'username', None) or getattr(user, 'email', None) or 'admin')

    @staticmethod
    def _serialize(row):
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}

    @staticmethod
    def overview(db):
        executions = db.query(DRExecution).order_by(DRExecution.id.desc()).limit(30).all()
        runbooks = db.query(DRRecoveryRunbook).filter(DRRecoveryRunbook.status == 'approved').order_by(DRRecoveryRunbook.id.desc()).limit(50).all()
        return {'executions':[DRExecutionService._serialize(x) for x in executions], 'approved_runbooks':[DRExecutionService._serialize(x) for x in runbooks], 'capabilities':DRStagingAdapters.capabilities(), 'total':db.query(DRExecution).count()}

    @staticmethod
    def create(db, runbook_id: int, payload: dict):
        runbook = db.get(DRRecoveryRunbook, runbook_id)
        if not runbook: raise ValueError('Runbook not found')
        if runbook.status != 'approved': raise ValueError('Only an approved runbook can be orchestrated')
        if not runbook.steps: raise ValueError('Runbook has no steps')
        if any(item.get('requires_health_check') is not True for item in runbook.steps):
            raise ValueError('Every recovery step must have a health gate before orchestration')
        if payload.get('environment', 'staging') != 'staging': raise ValueError('Only isolated staging execution is supported')
        dr_run_id = payload.get('dr_run_id')
        if dr_run_id is not None:
            source = db.get(DisasterRecoveryRun, int(dr_run_id))
            if not source or source.status != 'completed' or source.mode != 'simulation':
                raise ValueError('A completed simulation run is required as the source for staging restore')
        row = DRExecution(runbook_id=runbook.id, dr_run_id=int(dr_run_id) if dr_run_id is not None else None, status='awaiting_approval', environment='staging', summary={'safety':'staging_only','production_supported':False})
        db.add(row); db.flush()
        ordered_items = sorted(runbook.steps or [], key=lambda x:int(x.get('sequence', 999)))
        keys = [str(item.get('key') or '').strip().lower() for item in ordered_items]
        if len(keys) != len(set(keys)):
            db.rollback(); raise ValueError('Runbook contains duplicate step keys')
        allowed_keys = {'database','redis','backend','gateway'}
        if any(key not in allowed_keys for key in keys):
            db.rollback(); raise ValueError('Runbook contains an unsupported or unnamed step')
        known = set(keys); resolved = set()
        for item, key in zip(ordered_items, keys):
            dependencies = [str(x).strip().lower() for x in (item.get('depends_on') or [])]
            if key in dependencies or any(dep not in known for dep in dependencies):
                db.rollback(); raise ValueError(f'Invalid dependencies for step {key}')
            if not set(dependencies).issubset(resolved):
                db.rollback(); raise ValueError('Runbook steps must be topologically ordered; dependencies must appear before dependents')
            resolved.add(key)
            step = DRExecutionStep(execution_id=row.id, step_key=key, step_name=str(item.get('name') or key)[:160], sequence=int(item.get('sequence', 1)), depends_on=dependencies, status='pending')
            db.add(step)
        db.commit(); db.refresh(row)
        return DRExecutionService.detail(db, row.id)

    @staticmethod
    def detail(db, execution_id: int):
        row = db.get(DRExecution, execution_id)
        if not row: raise ValueError('Execution not found')
        steps = db.query(DRExecutionStep).filter(DRExecutionStep.execution_id==row.id).order_by(DRExecutionStep.sequence.asc()).all()
        result = DRExecutionService._serialize(row); result['steps']=[DRExecutionService._serialize(x) for x in steps]
        return result

    @staticmethod
    def approve(db, execution_id: int, user, confirmation: str):
        row = db.get(DRExecution, execution_id)
        if not row: raise ValueError('Execution not found')
        if row.status != 'awaiting_approval': raise ValueError('Execution is not awaiting approval')
        if confirmation != EXECUTION_CONFIRMATION: raise ValueError(f'Confirmation phrase must be {EXECUTION_CONFIRMATION}')
        caps = DRStagingAdapters.capabilities()
        if not caps['enabled']: raise ValueError('Staging adapters are disabled; configure DR_STAGING_ENABLED=true')
        available = {x['key'] for x in caps['adapters'] if x.get('available')}
        if not available: raise ValueError('No staging adapter is available')
        steps = db.query(DRExecutionStep).filter(DRExecutionStep.execution_id==row.id).all()
        required = {x.step_key for x in steps}
        if 'database' in required:
            if row.dr_run_id is None: raise ValueError('Database recovery requires a completed simulation run with a verified backup (dr_run_id)')
            if not ({'sqlite_staging_restore','postgres_staging_restore'} & available): raise ValueError('No database staging restore adapter is configured')
        if 'redis' in required and 'redis_health_probe' not in available: raise ValueError('Redis health probe is not configured')
        if required.intersection({'backend','gateway'}) and 'http_health_probe' not in available: raise ValueError('HTTP staging health probes are not configured')
        row.status='approved'; row.approved_by=DRExecutionService._actor(user); row.summary={**(row.summary or {}),'approval_confirmation':'verified','approved_at':datetime.utcnow().isoformat()}
        db.commit(); db.refresh(row)
        return DRExecutionService.detail(db,row.id)

    @staticmethod
    def _run_probe(step_key: str):
        probes = DRStagingAdapters._read_only_probes()
        if step_key == 'redis':
            selected = [x for x in probes if x.get('adapter') == 'redis_health_probe']
        elif step_key == 'backend':
            all_http = [x for x in probes if x.get('adapter') == 'http_health_probe']
            selected = [x for x in all_http if ('api' in x.get('url','').lower() or 'backend' in x.get('url','').lower())] or all_http
        else:
            all_http = [x for x in probes if x.get('adapter') == 'http_health_probe']
            selected = [x for x in all_http if ('gateway' in x.get('url','').lower() or 'frontend' in x.get('url','').lower())] or all_http
        if not selected: return {'status':'failed','detail':f'No configured staging health probe for {step_key}','mutated':False}
        failures=[x for x in selected if x.get('status')!='healthy']
        return {'status':'completed' if not failures else 'failed','probes':selected,'mutated':False}

    @staticmethod
    def _execute_non_database(step_key: str):
        started=time.monotonic(); result=DRExecutionService._run_probe(step_key)
        return result, round(time.monotonic()-started,3), 'read_only_health_probe'

    @staticmethod
    def advance(db, execution_id: int):
        row=db.get(DRExecution,execution_id)
        if not row: raise ValueError('Execution not found')
        if row.status not in ('approved','running'): raise ValueError('Execution must be approved before advancing')
        if not DRStagingAdapters.capabilities().get('enabled'):
            raise ValueError('Staging adapters were disabled after approval; execution is blocked')
        steps=db.query(DRExecutionStep).filter(DRExecutionStep.execution_id==row.id).order_by(DRExecutionStep.sequence.asc()).all()
        completed={x.step_key for x in steps if x.status=='completed'}
        pending=[x for x in steps if x.status=='pending' and set(x.depends_on or []).issubset(completed)]
        if not pending:
            if all(x.status=='completed' for x in steps):
                row.status='completed'; row.completed_at=datetime.utcnow(); row.duration_seconds=round((row.completed_at-(row.started_at or row.created_at)).total_seconds(),3)
                row.summary={**(row.summary or {}),'completed_steps':len(steps),'failed_steps':0}
                db.commit(); return DRExecutionService.detail(db,row.id)
            if any(x.status=='failed' for x in steps): raise ValueError('Execution is failed; resolve the failed step or abort')
            raise ValueError('No dependency-ready steps are available; check the runbook dependency graph')
        if row.started_at is None: row.started_at=datetime.utcnow()
        row.status='running'; db.commit()
        # Execute independent read-only probes concurrently; database restore remains isolated and sequential.
        results=[]
        db_steps=[x for x in pending if x.step_key=='database']
        other_steps=[x for x in pending if x.step_key!='database']
        for step in db_steps:
            started=time.monotonic()
            try:
                if row.dr_run_id is None: raise ValueError('Database step requires a completed simulation run with a verified backup (dr_run_id)')
                restored=DRStagingAdapters.restore_to_staging(db,row.dr_run_id,row.approved_by,True,CONFIRMATION)
                result={'status':'completed','adapter':restored.adapter,'result':restored.result,'mutated':True,'scope':'isolated_staging_only'}
                step.status='completed'; step.adapter=restored.adapter; step.result=result; step.duration_seconds=round(time.monotonic()-started,3); step.completed_at=datetime.utcnow()
            except Exception as exc:
                step.status='failed'; step.result={'status':'failed','detail':str(exc)[:1000],'mutated':False}; step.duration_seconds=round(time.monotonic()-started,3); step.completed_at=datetime.utcnow()
        if other_steps:
            with ThreadPoolExecutor(max_workers=min(4,len(other_steps))) as pool:
                futures={pool.submit(DRExecutionService._execute_non_database,s.step_key):s for s in other_steps}
                for future in as_completed(futures):
                    step=futures[future]
                    try:
                        result,duration,adapter=future.result(); step.result=result; step.duration_seconds=duration; step.adapter=adapter; step.completed_at=datetime.utcnow(); step.status=result.get('status','failed')
                    except Exception as exc:
                        step.status='failed'; step.result={'status':'failed','detail':str(exc)[:1000],'mutated':False}; step.completed_at=datetime.utcnow()
        failed=[x for x in pending if x.status=='failed']
        if failed:
            row.status='failed'; row.summary={**(row.summary or {}),'failed_step_keys':[x.step_key for x in failed],'stop_reason':'Health gate failed; dependent stages were not executed.'}
            for step in steps:
                if step.status=='pending': step.status='blocked'; step.result={'detail':'Blocked because an earlier health gate failed.','mutated':False}
        else:
            row.summary={**(row.summary or {}),'last_wave':[x.step_key for x in pending],'completed_steps':sum(1 for x in steps if x.status=='completed')}
            if all(x.status=='completed' for x in steps):
                row.status='completed'; row.completed_at=datetime.utcnow(); row.duration_seconds=round((row.completed_at-(row.started_at or row.created_at)).total_seconds(),3)
                row.summary={**(row.summary or {}),'completed_steps':len(steps),'failed_steps':0}
        db.commit(); db.refresh(row)
        return DRExecutionService.detail(db,row.id)

    @staticmethod
    def abort(db, execution_id: int, user):
        row=db.get(DRExecution,execution_id)
        if not row: raise ValueError('Execution not found')
        if row.status in ('completed','aborted'): raise ValueError('Execution is already terminal')
        row.status='aborted'; row.completed_at=datetime.utcnow(); row.summary={**(row.summary or {}),'aborted_by':DRExecutionService._actor(user),'stop_reason':'Administrator requested stop.'}
        for step in db.query(DRExecutionStep).filter(DRExecutionStep.execution_id==row.id,DRExecutionStep.status=='pending').all(): step.status='blocked'; step.result={'detail':'Blocked by administrator abort.','mutated':False}
        db.commit(); db.refresh(row)
        return DRExecutionService.detail(db,row.id)
