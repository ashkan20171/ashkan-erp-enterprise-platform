from datetime import datetime
from backend.app.models.ai_operations import AIDecision
from backend.app.models.bpm_intelligence import HumanTask, ProcessSLA, ProcessEscalation
from app.services.bpm_optimization import BPMOptimization

class AIOperations:
    @staticmethod
    def analyze(db):
        base = BPMOptimization.baseline(db)
        tasks = db.query(HumanTask).filter(HumanTask.status.in_(['pending','in_progress'])).all()
        overdue = sum(1 for t in tasks if t.due_at and t.due_at < datetime.utcnow())
        open_escalations = db.query(ProcessEscalation).filter(ProcessEscalation.status=='open').count()
        sla_risk = min(100, base['failure_rate_percent'] * 4 + base['retry_rate_percent'] * 2 + overdue * 8 + open_escalations * 5 + (20 if base['avg_approval_minutes'] > 240 else 0))
        confidence = max(55, min(98, 96 - (10 if len(tasks) < 3 else 0) - (8 if len(db.query(ProcessSLA).all()) < 2 else 0)))
        recommendations=[]
        if overdue: recommendations.append({'type':'reassign','title':'بازتخصیص وظایف معوق','reason':f'{overdue} وظیفه از SLA عبور کرده است.','risk':'medium'})
        if base['failure_rate_percent'] > 5: recommendations.append({'type':'retry','title':'Retry کنترل‌شده','reason':'نرخ Failure بالاست؛ Retry محدود و idempotent پیشنهاد می‌شود.','risk':'medium'})
        if open_escalations: recommendations.append({'type':'escalate','title':'Escalation هوشمند','reason':f'{open_escalations} مورد Escalation باز است.','risk':'high'})
        if not recommendations: recommendations.append({'type':'monitor','title':'پایش خودکار','reason':'اقدام پرریسک ضروری شناسایی نشد.','risk':'low'})
        return {'generated_at':datetime.utcnow().isoformat(),'workload':len(tasks),'overdue_tasks':overdue,'open_escalations':open_escalations,'risk_score':round(sla_risk,1),'confidence':round(confidence,1),'recommendations':recommendations}

    @staticmethod
    def decide(db, payload):
        analysis=AIOperations.analyze(db)
        rec=payload.get('recommendation') or (analysis['recommendations'][0] if analysis['recommendations'] else {})
        risk={'low':15,'medium':45,'high':75,'critical':95}.get(rec.get('risk','medium'),45)
        human_required=risk >= 40 or payload.get('force_human',False)
        item=AIDecision(decision_type=payload.get('decision_type','process_action'),context={'analysis':analysis,'input':payload.get('input',{})},recommendation=rec,action=rec.get('type'),confidence=analysis['confidence'],risk_score=risk,human_required=human_required,status='proposed')
        db.add(item); db.commit(); db.refresh(item)
        return {'id':item.id,'recommendation':rec,'confidence':item.confidence,'risk_score':item.risk_score,'human_required':item.human_required,'status':item.status}

    @staticmethod
    def simulate(db,payload):
        analysis=AIOperations.analyze(db)
        risk_factor=max(.5,min(1.5,float(payload.get('risk_factor',1))))
        volume=max(.5,min(2,float(payload.get('volume_factor',1))))
        return {'baseline':analysis,'projected_risk_score':round(min(100,analysis['risk_score']*risk_factor*volume),1),'projected_workload':round(analysis['workload']*volume),'recommended_guardrail':'human_approval' if analysis['risk_score']*risk_factor*volume>=40 else 'auto_allowed'}
