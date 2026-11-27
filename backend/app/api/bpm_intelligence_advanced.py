from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from backend.app.models.bpm_intelligence import HumanTask, ProcessSLA, ProcessEscalation
from backend.app.models.bpm_intelligence_advanced import TaskDelegation, ApprovalPolicy
from backend.app.models.process_orchestration import ProcessInstance, ProcessNodeExecution, ProcessApproval

router=APIRouter(prefix='/api/v1/bpm-intelligence',tags=['BPM Intelligence'])

def username(user): return getattr(user,'username',None) or (user.get('username') if isinstance(user,dict) else 'user')
def is_admin(user): return (getattr(user,'role',None) or (user.get('role') if isinstance(user,dict) else None))=='admin'

@router.get('/analytics')
def analytics(db:Session=Depends(get_db)):
    now=datetime.utcnow(); tasks=db.query(HumanTask).all(); slas=db.query(ProcessSLA).all(); execs=db.query(ProcessNodeExecution).all(); approvals=db.query(ProcessApproval).all()
    completed=[t for t in tasks if t.completed_at and t.created_at]
    durations=[(t.completed_at-t.created_at).total_seconds()/60 for t in completed]
    approval_decided=[a for a in approvals if a.decided_at]
    approval_durations=[]
    for a in approval_decided:
        if a.created_at: approval_durations.append((a.decided_at-a.created_at).total_seconds()/60)
    retries=sum(max(0,(e.attempt or 1)-1) for e in execs)
    failed=sum(e.status=='failed' for e in execs)
    avg=lambda xs: round(sum(xs)/len(xs),1) if xs else 0
    bottlenecks=sorted([{'node_id':e.node_id,'duration_minutes':round((e.completed_at-e.started_at).total_seconds()/60,1)} for e in execs if e.completed_at and e.started_at],key=lambda x:x['duration_minutes'],reverse=True)[:5]
    return {'tasks_total':len(tasks),'completed_tasks':len(completed),'avg_task_minutes':avg(durations),'avg_approval_minutes':avg(approval_durations),'sla_compliance_percent':round(100*sum(s.status!='breached' for s in slas)/len(slas),1) if slas else 100,'retry_rate_percent':round(100*retries/max(len(execs),1),1),'failure_rate_percent':round(100*failed/max(len(execs),1),1),'bottlenecks':bottlenecks,'generated_at':now}

@router.get('/delegations')
def delegations(db:Session=Depends(get_db)):
    return [{'id':x.id,'task_id':x.task_id,'from_user':x.from_user,'to_user':x.to_user,'reason':x.reason,'active':x.active,'created_at':x.created_at} for x in db.query(TaskDelegation).order_by(TaskDelegation.id.desc()).limit(100).all()]

@router.post('/tasks/{task_id}/claim')
def claim(task_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    task=db.query(HumanTask).filter(HumanTask.id==task_id).first()
    if not task: raise HTTPException(404,'Human task not found')
    if task.status!='pending': raise HTTPException(409,'Task is not pending')
    task.assignee=username(user); task.assignment_type='user'; db.commit(); return {'id':task.id,'assignee':task.assignee}

@router.post('/tasks/{task_id}/delegate')
def delegate(task_id:int,payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    task=db.query(HumanTask).filter(HumanTask.id==task_id).first()
    target=payload.get('to_user')
    if not task or not target: raise HTTPException(400,'Task and to_user are required')
    current=username(user)
    if task.assignee and task.assignee not in (current,'manager') and not is_admin(user): raise HTTPException(403,'Task is assigned to another user')
    db.query(TaskDelegation).filter(TaskDelegation.task_id==task.id,TaskDelegation.active==True).update({'active':False})
    db.add(TaskDelegation(task_id=task.id,from_user=current,to_user=target,reason=payload.get('reason')))
    task.assignee=target; task.assignment_type='user'; db.commit(); return {'id':task.id,'assignee':target}

@router.get('/approval-policies')
def policies(db:Session=Depends(get_db)):
    return [{'id':x.id,'node_id':x.node_id,'mode':x.mode,'required_count':x.required_count,'approver_role':x.approver_role,'delegation_allowed':x.delegation_allowed,'config':x.config,'enabled':x.enabled} for x in db.query(ApprovalPolicy).order_by(ApprovalPolicy.id.desc()).all()]

@router.post('/approval-policies')
def upsert_policy(payload:dict,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if not is_admin(user): raise HTTPException(403,'Admin permission required')
    node_id=payload.get('node_id'); mode=payload.get('mode','single')
    if not node_id or mode not in ('single','all','majority'): raise HTTPException(400,'node_id and valid mode are required')
    p=db.query(ApprovalPolicy).filter(ApprovalPolicy.node_id==node_id).first()
    if not p: p=ApprovalPolicy(node_id=node_id); db.add(p)
    p.mode=mode; p.required_count=max(1,int(payload.get('required_count',1))); p.approver_role=payload.get('approver_role'); p.delegation_allowed=bool(payload.get('delegation_allowed',True)); p.config=payload.get('config') or {}; p.enabled=bool(payload.get('enabled',True)); db.commit(); return {'id':p.id}
