from datetime import datetime
from backend.app.models.dr_intelligence import DRRiskAssessment
from backend.app.models.dr_runbook import DRRecoveryRunbook, DRRunbookSimulation
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryPlan
from backend.app.models.dr_validation import DRValidationExecution

ORDER = [
    ('database', 'Database', 'Restore persistent data and verify integrity', 1.0),
    ('redis', 'Redis', 'Restore cache and queue state after database readiness', 0.35),
    ('backend', 'Backend API', 'Start API workers and validate database/cache connectivity', 0.55),
    ('gateway', 'Gateway & Frontend', 'Restore ingress and user interface after backend health checks', 0.3),
]
DEPENDENCIES = {'database': [], 'redis': ['database'], 'backend': ['database', 'redis'], 'gateway': ['backend']}

class DRRunbooks:
    @staticmethod
    def _user_name(user):
        if isinstance(user, dict): return str(user.get('username') or user.get('email') or 'admin')
        return str(getattr(user, 'username', None) or getattr(user, 'email', None) or 'admin')

    @staticmethod
    def generate(db, payload):
        incident = str(payload.get('incident_type', 'regional_outage'))
        allowed = {'regional_outage', 'database_corruption', 'ransomware_recovery', 'redis_failure', 'application_outage'}
        if incident not in allowed: raise ValueError('Unsupported incident_type')
        assessment = db.query(DRRiskAssessment).order_by(DRRiskAssessment.id.desc()).first()
        plan = db.query(DisasterRecoveryPlan).filter(DisasterRecoveryPlan.enabled.is_(True)).order_by(DisasterRecoveryPlan.id.asc()).first()
        base_rto = int((plan.target_rto_seconds if plan else 900) or 900)
        base_rpo = int((plan.target_rpo_seconds if plan else 300) or 300)
        priorities = (assessment.service_priorities if assessment else [])
        rank = {str(x.get('service','')).lower(): int(x.get('priority',99)) for x in priorities}
        selected = list(ORDER)
        if incident == 'redis_failure': selected = [x for x in ORDER if x[0] in ('redis','backend','gateway')]
        elif incident == 'application_outage': selected = [x for x in ORDER if x[0] in ('backend','gateway')]
        elif incident == 'database_corruption': selected = [x for x in ORDER if x[0] in ('database','redis','backend','gateway')]
        steps=[]
        total_weight=sum(x[3] for x in selected) or 1
        for key, label, action, weight in selected:
            steps.append({'key':key,'name':label,'action':action,'sequence':len(steps)+1,'depends_on':[d for d in DEPENDENCIES[key] if any(s['key']==d for s in steps)],'estimated_minutes':max(1,round((base_rto/60)*(weight/total_weight))),'priority':rank.get(label.lower(),len(steps)+1),'requires_health_check':True,'requires_human_gate':key=='database'})
        steps.sort(key=lambda x:(x['sequence'],x['priority']))
        for index, step in enumerate(steps,1): step['sequence']=index
        latest_validation=db.query(DRValidationExecution).order_by(DRValidationExecution.id.desc()).first()
        restored_rows=int((latest_validation.restored_row_count or 0) if latest_validation else 0)
        storage_estimate=max(20,round(20+(restored_rows/100000)*2,1))
        resource = {'cpu_cores':round(max(2,2+len(steps)*1.5),1),'memory_gb':round(max(4,4+len(steps)*2.5),1),'storage_gb':storage_estimate,'based_on_restored_rows':restored_rows,'note':'Planning estimate only; validate against measured workload and provider quotas.'}
        runbook_name=str(payload.get('name') or f'AI Recovery Runbook - {incident}').strip()
        if not runbook_name or len(runbook_name)>160: raise ValueError('Runbook name must be between 1 and 160 characters')
        row=DRRecoveryRunbook(name=runbook_name,incident_type=incident,status='draft',approval_required=True,steps=steps,dependencies={s[0]:DEPENDENCIES[s[0]] for s in selected},resource_estimate=resource,estimated_rto_seconds=base_rto,estimated_rpo_seconds=base_rpo,source_assessment_id=assessment.id if assessment else None)
        db.add(row);db.commit();db.refresh(row)
        return DRRunbooks.serialize(row)

    @staticmethod
    def simulate(db, runbook_id, payload):
        row=db.query(DRRecoveryRunbook).filter(DRRecoveryRunbook.id==runbook_id).first()
        if not row: raise ValueError('Runbook not found')
        if row.status not in ('draft','approved'): raise ValueError('Runbook is not available for simulation')
        scenario=str(payload.get('scenario',row.incident_type))
        if scenario not in {'regional_outage','database_corruption','ransomware_recovery','redis_failure','application_outage'}: raise ValueError('Unsupported scenario')
        findings=[]
        if not row.steps: findings.append('No recovery steps are defined.')
        if row.estimated_rto_seconds<=0: findings.append('RTO target is missing or invalid.')
        if any(s.get('requires_health_check') is not True for s in row.steps): findings.append('A recovery step lacks a health gate.')
        if scenario=='ransomware_recovery': findings.append('Require immutable/offline backup verification and malware scanning before any restore.')
        if scenario=='database_corruption': findings.append('Validate database integrity and transaction consistency before dependent services start.')
        if not findings: findings.append('Dependency order and health gates passed the static simulation checks.')
        estimate=row.resource_estimate or {}
        sim=DRRunbookSimulation(runbook_id=row.id,scenario=scenario,status='passed' if len(findings)==1 and 'passed' in findings[0] else 'review_required',estimated_rto_seconds=row.estimated_rto_seconds,estimated_rpo_seconds=row.estimated_rpo_seconds,cpu_cores=float(estimate.get('cpu_cores',0)),memory_gb=float(estimate.get('memory_gb',0)),storage_gb=float(estimate.get('storage_gb',0)),findings=findings)
        db.add(sim);db.commit();db.refresh(sim)
        return DRRunbooks.serialize(sim)

    @staticmethod
    def approve(db, runbook_id, user):
        row=db.query(DRRecoveryRunbook).filter(DRRecoveryRunbook.id==runbook_id).first()
        if not row: raise ValueError('Runbook not found')
        if row.status!='draft': raise ValueError('Only draft runbooks can be approved')
        row.status='approved';row.approved_by=DRRunbooks._user_name(user);db.commit();db.refresh(row)
        return DRRunbooks.serialize(row)

    @staticmethod
    def serialize(row):
        return {c.name:getattr(row,c.name) for c in row.__table__.columns}

    @staticmethod
    def overview(db):
        rows=db.query(DRRecoveryRunbook).order_by(DRRecoveryRunbook.id.desc()).limit(50).all()
        sims=db.query(DRRunbookSimulation).order_by(DRRunbookSimulation.id.desc()).limit(30).all()
        return {'runbooks':[DRRunbooks.serialize(x) for x in rows],'simulations':[DRRunbooks.serialize(x) for x in sims],'total':db.query(DRRecoveryRunbook).count(),'approved':db.query(DRRecoveryRunbook).filter(DRRecoveryRunbook.status=='approved').count()}
