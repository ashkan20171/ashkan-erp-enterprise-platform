from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.app.models.process_orchestration import ProcessDefinition, ProcessStage, ProcessInstance, ProcessApproval
from app.services.bpm_runtime import BPMRuntime

class ProcessOrchestrator:
    @staticmethod
    def _matches(pattern: str, event_type: str) -> bool:
        return pattern == '*' or pattern == event_type or (pattern.endswith('.*') and event_type.startswith(pattern[:-2] + '.'))

    @classmethod
    def start_for_event(cls, db: Session, event: dict):
        created=[]
        for process in db.query(ProcessDefinition).filter(ProcessDefinition.enabled.is_(True)).all():
            if not cls._matches(process.event_pattern, event.get('event_type') or event.get('type','')): continue
            stages=db.query(ProcessStage).filter(ProcessStage.process_id==process.id).order_by(ProcessStage.stage_order).all()
            if not stages and not process.graph: continue
            now=datetime.utcnow()
            inst=ProcessInstance(process_id=process.id,event_id=str(event.get('id','')),event_type=event.get('event_type') or event.get('type',''),status='running',current_stage=1,started_at=now,due_at=now+timedelta(minutes=process.sla_minutes),context=event.get('payload') or event.get('data',{}))
            db.add(inst); db.flush()
            graph=process.graph or {}
            starts=[n for n in graph.get('nodes',[]) if n.get('type')=='start']
            if starts:
                BPMRuntime.enter(db,inst,str(starts[0].get('id')),dict(inst.context or {}))
            else:
                active=stages if process.execution_mode=='parallel' else stages[:1]
                inst.status='waiting_approval'
                for stage in active: db.add(ProcessApproval(instance_id=inst.id,stage_id=stage.id,status='pending'))
            created.append(inst.id)
        db.commit(); return created

    @staticmethod
    def decide(db: Session, approval_id:int, decision:str, user:str, comment:str=''):
        approval=db.query(ProcessApproval).filter(ProcessApproval.id==approval_id).first()
        if not approval or approval.status!='pending': raise ValueError('Approval is not pending')
        approval.status=decision; approval.decision_by=user; approval.comment=comment; approval.decided_at=datetime.utcnow()
        inst=db.query(ProcessInstance).filter(ProcessInstance.id==approval.instance_id).first()
        process=db.query(ProcessDefinition).filter(ProcessDefinition.id==inst.process_id).first()
        if approval.node_id and process:
            if decision=='rejected': inst.status='rejected'; inst.completed_at=datetime.utcnow()
            else:
                graph=process.graph or {}; outs=BPMRuntime.outgoing(graph,approval.node_id)
                inst.status='running'
                if outs: BPMRuntime.enter(db,inst,str(outs[0].get('target')),dict(inst.context or {}))
                else: inst.status='completed'; inst.completed_at=datetime.utcnow()
            db.commit(); return inst
        stages=db.query(ProcessStage).filter(ProcessStage.process_id==inst.process_id).order_by(ProcessStage.stage_order).all()
        if decision=='rejected': inst.status='rejected'; inst.completed_at=datetime.utcnow()
        else:
            next_stages=[s for s in stages if s.stage_order>inst.current_stage]
            if next_stages:
                inst.current_stage=next_stages[0].stage_order; db.add(ProcessApproval(instance_id=inst.id,stage_id=next_stages[0].id,status='pending')); inst.status='waiting_approval'
            else: inst.status='completed'; inst.completed_at=datetime.utcnow()
        db.commit(); return inst

    @staticmethod
    def advance_timers(db: Session):
        now=datetime.utcnow(); count=0
        for inst in db.query(ProcessInstance).filter(ProcessInstance.status=='waiting_timer').all():
            if inst.due_at and inst.due_at<=now:
                BPMRuntime.continue_timer(db,inst); count+=1
        db.commit(); return count

    @staticmethod
    def escalate_overdue(db:Session):
        now=datetime.utcnow(); count=0
        for approval in db.query(ProcessApproval).filter(ProcessApproval.status=='pending',ProcessApproval.escalated.is_(False)).all():
            stage=db.query(ProcessStage).filter(ProcessStage.id==approval.stage_id).first()
            if stage and now>approval.created_at+timedelta(minutes=stage.timeout_minutes): approval.escalated=True; count+=1
        db.commit(); return count

    @staticmethod
    def overview(db:Session):
        return {'processes':db.query(ProcessDefinition).count(),'active_processes':db.query(ProcessDefinition).filter(ProcessDefinition.enabled.is_(True)).count(),'running_instances':db.query(ProcessInstance).filter(ProcessInstance.status.in_(['running','waiting_approval'])).count(),'pending_approvals':db.query(ProcessApproval).filter(ProcessApproval.status=='pending').count(),'escalated':db.query(ProcessApproval).filter(ProcessApproval.escalated.is_(True)).count(),'completed':db.query(ProcessInstance).filter(ProcessInstance.status=='completed').count()}
