from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import hashlib
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryPlan, DisasterRecoveryRun, DisasterRecoveryStepRun
from backend.app.services.backup import BackupService

DEFAULT_STEPS = [
    {'key':'database','name':'Database Restore & Integrity','depends_on':[],'estimated_seconds':180},
    {'key':'redis','name':'Redis Cache & Queue Recovery','depends_on':['database'],'estimated_seconds':45},
    {'key':'backend','name':'Backend Services Recovery','depends_on':['database','redis'],'estimated_seconds':120},
    {'key':'frontend','name':'Frontend & Gateway Validation','depends_on':['backend'],'estimated_seconds':60},
]
ALLOWED_STEPS = {x['key'] for x in DEFAULT_STEPS}

class DisasterRecoveryOrchestrator:
    @staticmethod
    def _backup_inventory():
        rows = BackupService().list_backups()
        valid=[]
        for row in rows:
            path=Path(row.get('path',''))
            if not path.is_file():
                continue
            hasher=hashlib.sha256()
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    hasher.update(chunk)
            digest=hasher.hexdigest()
            valid.append({**row,'created_at':datetime.fromtimestamp(path.stat().st_mtime,tz=timezone.utc).isoformat(),'verified':digest == row.get('sha256'),'actual_sha256':digest})
        return valid

    @staticmethod
    def overview(db):
        plans=db.query(DisasterRecoveryPlan).count()
        runs=db.query(DisasterRecoveryRun).all()
        backups=DisasterRecoveryOrchestrator._backup_inventory()
        completed=[x for x in runs if x.status=='completed']
        avg_rto=round(sum(x.rto_seconds for x in completed)/len(completed),1) if completed else 0
        avg_rpo=round(sum(x.rpo_seconds for x in completed)/len(completed),1) if completed else 0
        return {'plans':plans,'runs':len(runs),'completed':len(completed),'pending_approval':sum(x.status=='pending_approval' for x in runs),'failed':sum(x.status=='failed' for x in runs),'average_rto_seconds':avg_rto,'average_rpo_seconds':avg_rpo,'backups':len(backups),'verified_backups':sum(x['verified'] for x in backups),'execution_mode':'simulation_only'}

    @staticmethod
    def create_plan(db,data):
        steps=data.get('steps') or DEFAULT_STEPS
        if any(not isinstance(x,dict) for x in steps): raise ValueError('Each recovery step must be an object')
        keys=[str(x.get('key','')) for x in steps]
        if not keys or len(keys)!=len(set(keys)) or any(k not in ALLOWED_STEPS for k in keys):
            raise ValueError('Plan steps contain unsupported or duplicate services')
        seen=set()
        normalized=[]
        for index,step in enumerate(steps,1):
            deps=list(step.get('depends_on') or [])
            if any(dep not in seen for dep in deps):
                raise ValueError(f"Step {step.get('key')} must follow its dependencies")
            normalized.append({'key':step['key'],'name':str(step.get('name') or step['key'])[:120], 'depends_on':deps,'estimated_seconds':max(1,min(86400,int(step.get('estimated_seconds',60))))})
            seen.add(step['key'])
        if 'database' not in seen or 'backend' not in seen:
            raise ValueError('Database and backend recovery steps are mandatory')
        plan=DisasterRecoveryPlan(name=str(data.get('name') or 'Enterprise DR Plan')[:160],description=str(data.get('description') or '')[:700],environment='simulation',target_rto_seconds=max(1,min(604800,int(data.get('target_rto_seconds',900)))),target_rpo_seconds=max(0,min(604800,int(data.get('target_rpo_seconds',300)))),require_approval=bool(data.get('require_approval',True)),steps=normalized)
        db.add(plan);db.commit();db.refresh(plan);return plan

    @staticmethod
    def create_run(db,plan_id,backup_file=''):
        plan=db.get(DisasterRecoveryPlan,plan_id)
        if not plan or not plan.enabled: raise ValueError('An enabled recovery plan is required')
        backups=DisasterRecoveryOrchestrator._backup_inventory()
        backup=next((x for x in backups if x['file']==backup_file),None) if backup_file else next((x for x in backups if x['verified']),None)
        preflight={'plan_enabled':True,'simulation_only':True,'dependencies_ordered':True,'backup_available':bool(backup),'backup_verified':bool(backup and backup['verified']),'checks':[]}
        preflight['checks']=[{'name':'Plan enabled','passed':True},{'name':'Recovery dependency order','passed':True},{'name':'Verified backup','passed':bool(backup and backup['verified'])}]
        status='pending_approval' if plan.require_approval else 'ready'
        run=DisasterRecoveryRun(plan_id=plan.id,status=status,mode='simulation',backup_file=backup['file'] if backup else '',backup_sha256=backup['sha256'] if backup else '',preflight=preflight,results={'message':'Preflight completed; no infrastructure has been modified.'})
        db.add(run);db.commit();db.refresh(run);return run

    @staticmethod
    def execute(db,run_id,approved_by='admin',approve=False):
        run=db.get(DisasterRecoveryRun,run_id)
        if not run: raise ValueError('Recovery run not found')
        if run.status not in ('pending_approval','ready'): raise ValueError('Recovery run is not executable')
        plan=db.get(DisasterRecoveryPlan,run.plan_id)
        if not plan or not plan.enabled: raise ValueError('Recovery plan is disabled')
        if plan.require_approval and not approve: raise ValueError('Administrator approval is required')
        if not run.preflight.get('backup_verified'):
            run.status='blocked';run.results={'message':'A verified backup is required before a recovery drill can proceed.','infrastructure_mutated':False};db.commit();db.refresh(run);return run
        # Re-verify the exact backup at execution time to avoid a stale or replaced artifact.
        current=next((x for x in DisasterRecoveryOrchestrator._backup_inventory() if x['file']==run.backup_file),None)
        if not current or not current.get('verified') or current.get('sha256') != run.backup_sha256:
            run.status='blocked';run.results={'message':'Backup is missing, changed, or failed integrity verification.','infrastructure_mutated':False};db.commit();db.refresh(run);return run
        # This phase deliberately performs a deterministic DR rehearsal only. Real restore adapters are not invoked.
        run.status='running';run.started_at=datetime.utcnow();db.flush()
        total=0; step_results=[]
        for index,step in enumerate(plan.steps or DEFAULT_STEPS,1):
            duration=float(step.get('estimated_seconds',60));total+=duration
            checks={'dependency_order_valid':True,'adapter_mode':'simulation','external_command_executed':False,'data_mutated':False}
            row=DisasterRecoveryStepRun(run_id=run.id,step_key=step['key'],step_name=step['name'],sequence=index,status='simulated_success',detail='Dependency and readiness checks passed; no restore command was executed.',duration_seconds=duration,checks=checks)
            db.add(row);step_results.append({'key':step['key'],'name':step['name'],'status':row.status,'duration_seconds':duration,'checks':checks})
        backup_time=datetime.fromisoformat(next((x['created_at'] for x in DisasterRecoveryOrchestrator._backup_inventory() if x['file']==run.backup_file),'').replace('Z','+00:00')) if run.backup_file else None
        rpo=max(0,(datetime.now(timezone.utc)-backup_time).total_seconds()) if backup_time else 0
        run.rto_seconds=round(total,1);run.rpo_seconds=round(rpo,1);run.status='completed';run.completed_at=datetime.utcnow();run.approved_by=str(approved_by or 'admin')[:120]
        run.results={'steps':step_results,'step_count':len(step_results),'rto_target_met':run.rto_seconds<=plan.target_rto_seconds,'rpo_target_met':run.rpo_seconds<=plan.target_rpo_seconds,'rto_seconds':run.rto_seconds,'rpo_seconds':run.rpo_seconds,'infrastructure_mutated':False,'execution_mode':'simulation_only','recommendations':(['Increase recovery capacity or optimize step durations to meet RTO.'] if run.rto_seconds>plan.target_rto_seconds else []) + (['Create more frequent backups to meet RPO.'] if run.rpo_seconds>plan.target_rpo_seconds else [])}
        db.commit();db.refresh(run);return run

    @staticmethod
    def abort(db,run_id):
        run=db.get(DisasterRecoveryRun,run_id)
        if not run: raise ValueError('Recovery run not found')
        if run.status in ('completed','blocked','aborted'): raise ValueError('Run cannot be aborted in its current state')
        run.status='aborted';run.completed_at=datetime.utcnow();run.results={**(run.results or {}),'message':'Run aborted by administrator.','infrastructure_mutated':False};db.commit();db.refresh(run);return run
