from datetime import datetime
from backend.app.models.bpm_intelligence import HumanTask, ProcessSLA, ProcessEscalation
from backend.app.models.process_orchestration import ProcessNodeExecution, ProcessApproval
from backend.app.models.bpm_optimization import BPMOptimizationRun, BPMOptimizationDecision

class BPMOptimization:
    @staticmethod
    def baseline(db):
        now = datetime.utcnow()
        tasks = db.query(HumanTask).all()
        slas = db.query(ProcessSLA).all()
        executions = db.query(ProcessNodeExecution).all()
        approvals = db.query(ProcessApproval).all()
        completed = [t for t in tasks if t.completed_at and t.created_at]
        durations = [(t.completed_at - t.created_at).total_seconds()/60 for t in completed]
        decided = [a for a in approvals if a.decided_at and a.created_at]
        approval_durations = [(a.decided_at-a.created_at).total_seconds()/60 for a in decided]
        node_durations = [((e.completed_at-e.started_at).total_seconds()/60, e.node_id) for e in executions if e.completed_at and e.started_at]
        retries = sum(max(0, (e.attempt or 1)-1) for e in executions)
        failed = sum(e.status == 'failed' for e in executions)
        return {
            'generated_at': now.isoformat(), 'tasks': len(tasks), 'completed_tasks': len(completed),
            'avg_task_minutes': round(sum(durations)/len(durations),1) if durations else 0,
            'avg_approval_minutes': round(sum(approval_durations)/len(approval_durations),1) if approval_durations else 0,
            'sla_count': len(slas), 'sla_breached': sum(s.status == 'breached' for s in slas),
            'sla_compliance_percent': round(100 * sum(s.status != 'breached' for s in slas)/len(slas),1) if slas else 100,
            'retry_rate_percent': round(100*retries/max(len(executions),1),1),
            'failure_rate_percent': round(100*failed/max(len(executions),1),1),
            'open_escalations': db.query(ProcessEscalation).filter(ProcessEscalation.status=='open').count(),
            'bottleneck': {'node_id': max(node_durations)[1], 'duration_minutes': round(max(node_durations)[0],1)} if node_durations else None,
        }

    @staticmethod
    def recommendations(base):
        rec = []
        if base['avg_approval_minutes'] > 240:
            rec.append({'code':'APPROVAL_DELAY','severity':'high','title':'کاهش زمان Approval','detail':'میانگین زمان تأیید بالاست؛ Approval Chain را کوتاه یا موازی کنید.','impact_percent':20,'action':'parallelize_approval'})
        if base['sla_breached'] > 0:
            rec.append({'code':'SLA_BREACH','severity':'critical','title':'کنترل SLAهای نقض‌شده','detail':'برای Nodeهای پرریسک Warning زودتر و Escalation چندسطحی فعال کنید.','impact_percent':25,'action':'tighten_sla'})
        if base['retry_rate_percent'] > 10:
            rec.append({'code':'RETRY_RATE','severity':'high','title':'کاهش Retry','detail':'Nodeهای دارای Retry بالا را idempotent و ورودی‌های آن‌ها را validate کنید.','impact_percent':15,'action':'harden_actions'})
        if base['failure_rate_percent'] > 5:
            rec.append({'code':'FAILURE_RATE','severity':'high','title':'کاهش Failure','detail':'برای Actionهای شکست‌خورده timeout، retry policy و compensation تعریف کنید.','impact_percent':18,'action':'add_compensation'})
        if base['bottleneck'] and base['bottleneck']['duration_minutes'] > 120:
            rec.append({'code':'BOTTLENECK','severity':'medium','title':'رفع گلوگاه فرآیند','detail':f"Node {base['bottleneck']['node_id']} طولانی‌ترین زمان اجرا را دارد؛ آن را به چند مرحله تقسیم یا asynchronous کنید.",'impact_percent':22,'action':'split_bottleneck'})
        if base['open_escalations'] > 3:
            rec.append({'code':'ESCALATION_LOAD','severity':'medium','title':'کاهش بار Escalation','detail':'Routing و Assignment را بازتنظیم کنید تا Escalation به مدیر کمتر شود.','impact_percent':12,'action':'rebalance_assignment'})
        if not rec:
            rec.append({'code':'OPTIMAL','severity':'low','title':'فرآیند در وضعیت مناسب','detail':'مشکل بحرانی شناسایی نشد؛ پایش مستمر و بازبینی دوره‌ای پیشنهاد می‌شود.','impact_percent':5,'action':'monitor'})
        return rec

    @staticmethod
    def score(base):
        score = 100 - min(35, base['sla_breached']*10) - min(25, base['failure_rate_percent']*2) - min(20, base['retry_rate_percent']) - (10 if base['avg_approval_minutes'] > 240 else 0) - (10 if base['bottleneck'] and base['bottleneck']['duration_minutes'] > 120 else 0)
        return round(max(0, score),1)

    @staticmethod
    def analyze(db):
        base = BPMOptimization.baseline(db)
        rec = BPMOptimization.recommendations(base)
        score = BPMOptimization.score(base)
        run = BPMOptimizationRun(optimization_score=score, baseline=base, recommendations=rec)
        db.add(run); db.commit(); db.refresh(run)
        return {'id': run.id, 'optimization_score': score, 'baseline': base, 'recommendations': rec, 'created_at': run.created_at}

    @staticmethod
    def simulate(base, payload):
        sla_factor = max(0.5, min(1.5, float(payload.get('sla_factor', 1))))
        approval_factor = max(0.5, min(1.5, float(payload.get('approval_factor', 1))))
        retry_factor = max(0.5, min(1.2, float(payload.get('retry_factor', 1))))
        projected = dict(base)
        projected['avg_approval_minutes'] = round(base['avg_approval_minutes'] * approval_factor,1)
        projected['retry_rate_percent'] = round(base['retry_rate_percent'] * retry_factor,1)
        projected['sla_breached'] = max(0, round(base['sla_breached'] * sla_factor))
        projected['sla_compliance_percent'] = round(100 if projected['sla_count']==0 else 100*(projected['sla_count']-projected['sla_breached'])/projected['sla_count'],1)
        projected['projected_score'] = BPMOptimization.score(projected)
        projected['score_delta'] = round(projected['projected_score'] - BPMOptimization.score(base),1)
        return projected
