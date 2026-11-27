from datetime import datetime, timedelta
from backend.app.models.bpm_intelligence import HumanTask, ProcessSLA, ProcessEscalation

class BPMIntelligence:
    @staticmethod
    def create_task(db, instance_id, node_id, title, schema=None, assignee=None, due_minutes=1440):
        task = HumanTask(instance_id=instance_id,node_id=node_id,title=title,assignee=assignee,form_schema=schema or {'fields':[]},due_at=datetime.utcnow()+timedelta(minutes=due_minutes))
        db.add(task); return task

    @staticmethod
    def create_sla(db, instance_id, node_id=None, target_minutes=1440, warning_percent=80):
        sla=ProcessSLA(instance_id=instance_id,node_id=node_id,target_minutes=target_minutes,warning_percent=warning_percent)
        db.add(sla); return sla

    @staticmethod
    def scan_slas(db):
        now=datetime.utcnow(); changed=[]; escalated=0
        for sla in db.query(ProcessSLA).filter(ProcessSLA.status.in_(['on_track','warning'])).all():
            start=sla.created_at
            elapsed=max(0,(now-start).total_seconds()/60)
            if elapsed >= sla.target_minutes:
                sla.status='breached'; sla.breached_at=sla.breached_at or now
                db.add(ProcessEscalation(instance_id=sla.instance_id,node_id=sla.node_id,level=1,target_type='role',target='manager',reason='SLA breach'))
                escalated+=1; changed.append(sla.id)
            elif elapsed >= sla.target_minutes*(sla.warning_percent/100):
                sla.status='warning'; sla.warning_sent=True; changed.append(sla.id)
        return {'changed':len(changed),'breached':sum(1 for x in changed if True) if changed else 0,'escalated':escalated}

    @staticmethod
    def overview(db):
        tasks=db.query(HumanTask).all(); slas=db.query(ProcessSLA).all(); esc=db.query(ProcessEscalation).all()
        return {'tasks_total':len(tasks),'pending_tasks':sum(x.status=='pending' for x in tasks),'overdue_tasks':sum(x.due_at and x.due_at<datetime.utcnow() and x.status=='pending' for x in tasks),'sla_total':len(slas),'sla_breached':sum(x.status=='breached' for x in slas),'sla_warning':sum(x.status=='warning' for x in slas),'open_escalations':sum(x.status=='open' for x in esc)}
