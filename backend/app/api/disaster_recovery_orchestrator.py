from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryPlan, DisasterRecoveryRun, DisasterRecoveryStepRun
from backend.app.services.disaster_recovery_orchestrator import DisasterRecoveryOrchestrator
from backend.app.services.backup import BackupService
from backend.app.models.dr_staging_adapter import DRStagingAdapterExecution
from backend.app.services.dr_staging_adapters import DRStagingAdapters

router=APIRouter(prefix='/api/v1/dr-orchestrator',tags=['Autonomous Disaster Recovery Orchestrator'])
def ser(row): return {c.name:getattr(row,c.name) for c in row.__table__.columns}

@router.get('/overview')
def overview(db:Session=Depends(get_db),user:User=Depends(get_current_user)): return DisasterRecoveryOrchestrator.overview(db)
@router.get('/backups')
def backups(db:Session=Depends(get_db),user:User=Depends(get_current_user)): return DisasterRecoveryOrchestrator._backup_inventory()
@router.post('/backups/create')
def create_backup(user:User=Depends(require_admin)):
    try: return BackupService().create()
    except Exception as exc: raise HTTPException(500,str(exc))
@router.get('/plans')
def plans(db:Session=Depends(get_db),user:User=Depends(get_current_user)): return [ser(x) for x in db.query(DisasterRecoveryPlan).order_by(DisasterRecoveryPlan.id.desc()).all()]
@router.post('/plans')
def create_plan(payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try: return ser(DisasterRecoveryOrchestrator.create_plan(db,payload))
    except (ValueError,TypeError) as exc: raise HTTPException(400,str(exc))
@router.get('/runs')
def runs(db:Session=Depends(get_db),user:User=Depends(get_current_user)): return [ser(x) for x in db.query(DisasterRecoveryRun).order_by(DisasterRecoveryRun.id.desc()).limit(100).all()]
@router.post('/plans/{plan_id}/runs')
def create_run(plan_id:int,payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try: return ser(DisasterRecoveryOrchestrator.create_run(db,plan_id,payload.get('backup_file','')))
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/runs/{run_id}/execute')
def execute(run_id:int,payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try: return ser(DisasterRecoveryOrchestrator.execute(db,run_id,getattr(user,'username','admin'),bool(payload.get('approved',False))))
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.post('/runs/{run_id}/abort')
def abort(run_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try: return ser(DisasterRecoveryOrchestrator.abort(db,run_id))
    except ValueError as exc: raise HTTPException(400,str(exc))
@router.get('/runs/{run_id}/steps')
def steps(run_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [ser(x) for x in db.query(DisasterRecoveryStepRun).filter(DisasterRecoveryStepRun.run_id==run_id).order_by(DisasterRecoveryStepRun.sequence).all()]


@router.get('/staging-adapters')
def staging_adapters(user:User=Depends(get_current_user)):
    return DRStagingAdapters.capabilities()

@router.get('/staging-executions')
def staging_executions(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [ser(x) for x in db.query(DRStagingAdapterExecution).order_by(DRStagingAdapterExecution.id.desc()).limit(100).all()]

@router.post('/runs/{run_id}/staging-restore')
def staging_restore(run_id:int,payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try:
        row=DRStagingAdapters.restore_to_staging(db,run_id,getattr(user,'username','admin'),bool(payload.get('approved',False)),str(payload.get('confirmation','')))
        return ser(row)
    except ValueError as exc: raise HTTPException(400,str(exc))
    except Exception as exc: raise HTTPException(500,str(exc)[:1200])

# Continuous backup validation and recovery-drill evidence.
from backend.app.models.dr_validation import DRValidationPolicy, DRValidationExecution
from backend.app.services.dr_validation import DRValidationService

@router.get('/validation/overview')
def validation_overview(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return DRValidationService.overview(db)

@router.get('/validation/policies')
def validation_policies(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [DRValidationService.serialize(x) for x in db.query(DRValidationPolicy).order_by(DRValidationPolicy.id.desc()).all()]

@router.post('/validation/policies')
def create_validation_policy(payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try: return DRValidationService.serialize(DRValidationService.create_policy(db,payload))
    except (ValueError,TypeError) as exc: raise HTTPException(400,str(exc))

@router.patch('/validation/policies/{policy_id}/toggle')
def toggle_validation_policy(policy_id:int,payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    row=db.get(DRValidationPolicy,policy_id)
    if not row: raise HTTPException(404,'Validation policy not found')
    row.enabled=bool(payload.get('enabled',not row.enabled))
    row.next_run_at=__import__('datetime').datetime.utcnow() if row.enabled else None
    db.commit();db.refresh(row);return DRValidationService.serialize(row)

@router.post('/validation/execute')
def execute_validation(payload:dict,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    try:
        policy_id=payload.get('policy_id')
        if policy_id:
            selected_policy=db.get(DRValidationPolicy,int(policy_id))
            if selected_policy and selected_policy.require_approval:
                raise HTTPException(400,'This policy requires approval; use the pending approval queue.')
        row=DRValidationService.validate(db,str(payload.get('backup_file','')),getattr(user,'username','admin'),policy_id,int(payload.get('max_backup_age_hours',8760)))
        return DRValidationService.serialize(row)
    except (ValueError,TypeError) as exc: raise HTTPException(400,str(exc))

@router.post('/validation/run-due')
def run_due_validations(db:Session=Depends(get_db),user:User=Depends(require_admin)):
    return DRValidationService.run_due(db,getattr(user,'username','admin'))

@router.get('/validation/executions')
def validation_executions(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [DRValidationService.serialize(x) for x in db.query(DRValidationExecution).order_by(DRValidationExecution.id.desc()).limit(200).all()]

@router.post('/validation/executions/{execution_id}/approve')
def approve_validation_execution(execution_id:int,db:Session=Depends(get_db),user:User=Depends(require_admin)):
    pending=db.get(DRValidationExecution,execution_id)
    if not pending or pending.status!='pending_approval': raise HTTPException(404,'Pending validation approval not found')
    policy=db.get(DRValidationPolicy,pending.policy_id) if pending.policy_id else None
    if not policy or not policy.enabled: raise HTTPException(400,'Validation policy is missing or disabled')
    current=next((x for x in DRValidationService._inventory() if x.get('file')==pending.backup_file),None)
    if not current or current.get('sha256')!=pending.backup_sha256: raise HTTPException(409,'Backup changed or disappeared after approval was requested; create a new validation request.')
    result=DRValidationService.validate(db,pending.backup_file,getattr(user,'username','admin'),policy.id,policy.max_backup_age_hours)
    pending.status='approved_and_executed';pending.completed_at=__import__('datetime').datetime.utcnow();pending.result={**(pending.result or {}),'approved_by':getattr(user,'username','admin'),'execution_id':result.id};db.commit()
    return {'approval':DRValidationService.serialize(pending),'execution':DRValidationService.serialize(result)}
