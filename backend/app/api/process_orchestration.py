from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.process_orchestration import ProcessOrchestrator
from app.services.workflow_designer import validate_graph, normalize_graph
from app.services.bpm_runtime import BPMRuntime
from backend.app.models.process_orchestration import ProcessDefinition, ProcessStage, ProcessApproval, ProcessInstance, ProcessNodeExecution, ProcessSubprocessRun
from backend.app.models.bpm_intelligence import HumanTask, ProcessSLA, ProcessEscalation
from app.services.bpm_intelligence import BPMIntelligence
from app.api.deps import get_current_user
router=APIRouter(prefix='/api/v1/process-orchestration',tags=['Process Orchestration'])
def admin(user):
    role=getattr(user,'role',None) or (user.get('role') if isinstance(user,dict) else None)
    if role!='admin': raise HTTPException(403,'Admin permission required')
@router.get('/overview')
def overview(db:Session=Depends(get_db)): return ProcessOrchestrator.overview(db)
@router.get('/processes')
def processes(db:Session=Depends(get_db)):
    return [{'id':p.id,'name':p.name,'event_pattern':p.event_pattern,'execution_mode':p.execution_mode,'enabled':p.enabled,'sla_minutes':p.sla_minutes,'designer_version':p.designer_version,'graph':normalize_graph(p.graph),'stages':[{'id':s.id,'name':s.name,'order':s.stage_order,'type':s.stage_type,'approver_role':s.approver_role,'timeout_minutes':s.timeout_minutes,'escalation_role':s.escalation_role} for s in db.query(ProcessStage).filter(ProcessStage.process_id==p.id).order_by(ProcessStage.stage_order).all()]} for p in db.query(ProcessDefinition).order_by(ProcessDefinition.id.desc()).all()]
@router.post('/processes')
def create_process(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    admin(user); p=ProcessDefinition(name=payload.get('name','New Process'),event_pattern=payload.get('event_pattern','sales.order.created'),execution_mode=payload.get('execution_mode','sequential'),sla_minutes=int(payload.get('sla_minutes',1440)),enabled=bool(payload.get('enabled',True)), max_retry_attempts=int(payload.get('max_retry_attempts',3)), escalation_enabled=bool(payload.get('escalation_enabled',True)), graph=normalize_graph(payload.get('graph')), designer_version='1.0'); db.add(p); db.flush()
    for i,s in enumerate(payload.get('stages',[]),1): db.add(ProcessStage(process_id=p.id,name=s.get('name',f'Stage {i}'),stage_order=i,stage_type=s.get('stage_type','approval'),approver_role=s.get('approver_role','manager'),timeout_minutes=int(s.get('timeout_minutes',1440)),escalation_role=s.get('escalation_role')))
    db.commit(); return {'id':p.id}
@router.get('/instances')
def instances(db:Session=Depends(get_db)): return [{'id':i.id,'process_id':i.process_id,'event_type':i.event_type,'status':i.status,'current_stage':i.current_stage,'started_at':i.started_at,'due_at':i.due_at} for i in db.query(ProcessInstance).order_by(ProcessInstance.id.desc()).limit(100).all()]
@router.get('/runtime/history/{instance_id}')
def runtime_history(instance_id:int,db:Session=Depends(get_db)):
    return [{'id':x.id,'node_id':x.node_id,'node_type':x.node_type,'branch_key':x.branch_key,'status':x.status,'attempt':x.attempt,'detail':x.detail,'started_at':x.started_at,'completed_at':x.completed_at} for x in db.query(ProcessNodeExecution).filter(ProcessNodeExecution.instance_id==instance_id).order_by(ProcessNodeExecution.id.asc()).all()]

@router.post('/runtime/{instance_id}/retry')
def retry_instance(instance_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    inst=db.query(ProcessInstance).filter(ProcessInstance.id==instance_id).first()
    if not inst: raise HTTPException(404,'Process instance not found')
    if inst.status!='waiting_retry': raise HTTPException(400,'Instance is not waiting for retry')
    BPMRuntime.continue_timer(db,inst); db.commit(); return {'id':inst.id,'status':inst.status}

@router.post('/runtime/{instance_id}/compensate')
def compensate_instance(instance_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    inst=db.query(ProcessInstance).filter(ProcessInstance.id==instance_id).first()
    if not inst: raise HTTPException(404,'Process instance not found')
    node_id=payload.get('node_id') or (inst.context or {}).get('_runtime',{}).get('node_id')
    if not node_id: raise HTTPException(400,'node_id is required')
    BPMRuntime.compensate(db,inst,node_id,dict(inst.context or {})); db.commit(); return {'id':inst.id,'status':inst.status}

@router.get('/subprocesses')
def subprocesses(db:Session=Depends(get_db)):
    return [{'id':x.id,'parent_instance_id':x.parent_instance_id,'child_instance_id':x.child_instance_id,'node_id':x.node_id,'status':x.status,'created_at':x.created_at} for x in db.query(ProcessSubprocessRun).order_by(ProcessSubprocessRun.id.desc()).limit(100).all()]

@router.get('/approvals')
def approvals(db:Session=Depends(get_db)): return [{'id':a.id,'instance_id':a.instance_id,'stage_id':a.stage_id,'node_id':a.node_id,'status':a.status,'decision_by':a.decision_by,'comment':a.comment,'escalated':a.escalated} for a in db.query(ProcessApproval).order_by(ProcessApproval.id.desc()).limit(100).all()]
@router.post('/approvals/{approval_id}/decide')
def decide(approval_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    decision=payload.get('decision')
    if decision not in ('approved','rejected'): raise HTTPException(400,'Decision must be approved or rejected')
    username=getattr(user,'username',None) or (user.get('username') if isinstance(user,dict) else 'user')
    try: inst=ProcessOrchestrator.decide(db,approval_id,decision,username,payload.get('comment',''))
    except ValueError as e: raise HTTPException(400,str(e))
    return {'id':inst.id,'status':inst.status,'current_stage':inst.current_stage}
@router.post('/escalate')
def escalate(db:Session=Depends(get_db),user=Depends(get_current_user)): admin(user); return {'escalated':ProcessOrchestrator.escalate_overdue(db)}


@router.post('/runtime/{instance_id}/advance')
def advance_instance(instance_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    inst=db.query(ProcessInstance).filter(ProcessInstance.id==instance_id).first()
    if not inst: raise HTTPException(404,'Process instance not found')
    if inst.status!='waiting_timer': raise HTTPException(400,'Instance is not waiting on a timer')
    if inst.due_at and inst.due_at > __import__('datetime').datetime.utcnow(): raise HTTPException(409,'Timer has not expired')
    BPMRuntime.continue_timer(db,inst); db.commit()
    return {'id':inst.id,'status':inst.status,'current_stage':inst.current_stage}

@router.post('/runtime/advance-timers')
def advance_timers(db:Session=Depends(get_db),user=Depends(get_current_user)):
    admin(user); return {'advanced':ProcessOrchestrator.advance_timers(db)}
@router.post('/designer/validate')
def validate_designer(payload:dict):
    return validate_graph(payload.get('graph'))

@router.post('/designer/normalize')
def normalize_designer(payload:dict):
    graph=normalize_graph(payload.get('graph'))
    result=validate_graph(graph)
    return {'graph':graph, **result}

@router.put('/processes/{process_id}/graph')
def update_graph(process_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    admin(user)
    process=db.query(ProcessDefinition).filter(ProcessDefinition.id==process_id).first()
    if not process: raise HTTPException(404,'Process not found')
    graph=normalize_graph(payload.get('graph'))
    validation=validate_graph(graph)
    if not validation['valid']: raise HTTPException(400, {'message':'Invalid workflow graph','errors':validation['errors']})
    process.graph=graph; process.designer_version=str(payload.get('designer_version','1.0')); db.commit()
    return {'id':process.id,'graph':graph,'validation':validation}


@router.get('/intelligence/overview')
def intelligence_overview(db:Session=Depends(get_db)):
    return BPMIntelligence.overview(db)

@router.get('/tasks')
def human_tasks(db:Session=Depends(get_db)):
    return [{'id':x.id,'instance_id':x.instance_id,'node_id':x.node_id,'title':x.title,'status':x.status,'assignee':x.assignee,'form_schema':x.form_schema,'form_data':x.form_data,'due_at':x.due_at} for x in db.query(HumanTask).order_by(HumanTask.id.desc()).limit(100).all()]

@router.post('/tasks/{task_id}/complete')
def complete_task(task_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    task=db.query(HumanTask).filter(HumanTask.id==task_id).first()
    if not task: raise HTTPException(404,'Human task not found')
    task.form_data=payload.get('form_data',payload); task.status='completed'; task.completed_at=__import__('datetime').datetime.utcnow(); db.commit()
    return {'id':task.id,'status':task.status}

@router.get('/sla')
def sla_list(db:Session=Depends(get_db)):
    return [{'id':x.id,'instance_id':x.instance_id,'node_id':x.node_id,'target_minutes':x.target_minutes,'warning_percent':x.warning_percent,'status':x.status,'warning_sent':x.warning_sent,'breached_at':x.breached_at} for x in db.query(ProcessSLA).order_by(ProcessSLA.id.desc()).limit(100).all()]

@router.post('/sla/scan')
def scan_sla(db:Session=Depends(get_db),user=Depends(get_current_user)):
    admin(user); result=BPMIntelligence.scan_slas(db); db.commit(); return result

@router.get('/escalations')
def escalations(db:Session=Depends(get_db)):
    return [{'id':x.id,'instance_id':x.instance_id,'node_id':x.node_id,'level':x.level,'target_type':x.target_type,'target':x.target,'reason':x.reason,'status':x.status,'created_at':x.created_at} for x in db.query(ProcessEscalation).order_by(ProcessEscalation.id.desc()).limit(100).all()]
