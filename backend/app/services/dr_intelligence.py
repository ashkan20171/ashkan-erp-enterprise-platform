from datetime import datetime, timedelta
from statistics import mean
from backend.app.models.dr_validation import DRValidationExecution, DRValidationPolicy
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryPlan
from backend.app.models.dr_intelligence import DRRiskAssessment

class DRIntelligence:
    @staticmethod
    def analyze(db, window_hours=168):
        window_hours=max(24,min(720,int(window_hours)))
        rows=db.query(DRValidationExecution).order_by(DRValidationExecution.id.desc()).limit(200).all()
        completed=[x for x in rows if x.status in ('passed','warning','failed')]
        recent=[x for x in completed if x.completed_at and x.completed_at >= datetime.utcnow()-timedelta(hours=window_hours)]
        sample=recent or completed
        failed=[x for x in sample if x.status=='failed']
        warning=[x for x in sample if x.status=='warning']
        fail_rate=(len(failed)/len(sample)) if sample else 0.15
        avg_rto=mean([max(0,float(x.rto_seconds or 0)) for x in sample]) if sample else 0
        avg_rpo=mean([max(0,float(x.rpo_seconds or 0)) for x in sample]) if sample else 0
        policies=db.query(DRValidationPolicy).filter(DRValidationPolicy.enabled.is_(True)).all()
        plans=db.query(DisasterRecoveryPlan).all()
        latest_backup=max([x for x in completed if x.completed_at],key=lambda x:x.completed_at,default=None)
        backup_age_hours=max(0,(datetime.utcnow()-latest_backup.completed_at).total_seconds()/3600) if latest_backup else 168
        max_age=min([p.max_backup_age_hours for p in policies],default=24)
        age_pressure=min(1,backup_age_hours/max(1,max_age))
        stale_pressure=0.25 if not latest_backup else age_pressure
        rto_targets=[max(1,int(p.target_rto_seconds or 900)) for p in plans]
        rpo_targets=[max(1,int(p.target_rpo_seconds or 300)) for p in plans]
        rto_target=min(rto_targets,default=900); rpo_target=min(rpo_targets,default=300)
        rto_pressure=min(1,avg_rto/rto_target) if avg_rto else (0.15 if sample else 0.35)
        rpo_pressure=min(1,avg_rpo/rpo_target) if avg_rpo else (0.1 if sample else 0.35)
        failure_probability=round(min(0.98, max(0.02, fail_rate*0.65+len(warning)/max(1,len(sample))*0.15+stale_pressure*0.20)),4)
        rto_breach=round(min(0.98,max(0.02,rto_pressure*0.75+failure_probability*0.25)),4)
        rpo_breach=round(min(0.98,max(0.02,rpo_pressure*0.75+stale_pressure*0.25)),4)
        risk=max(failure_probability,rto_breach,rpo_breach)
        readiness=round(max(0,min(100,100-(risk*55+stale_pressure*25+fail_rate*20))),1)
        level='critical' if risk>=0.75 else 'high' if risk>=0.5 else 'medium' if risk>=0.28 else 'low'
        findings=[]; recs=[]
        if not sample: findings.append('Insufficient recovery validation history'); recs.append('Run an isolated staging recovery drill to establish a baseline.')
        if fail_rate>0: findings.append(f'{len(failed)} failed validation(s) in the analysis sample'); recs.append('Investigate failed restore validations and repair the affected backup pipeline.')
        if backup_age_hours>max_age: findings.append('Latest validated backup is older than the active policy limit'); recs.append('Increase backup cadence and validate the newest backup.')
        if rto_pressure>=0.8: findings.append('Observed recovery time is close to or above the strictest RTO target'); recs.append('Reduce restore bottlenecks and prioritize critical dependencies.')
        if rpo_pressure>=0.8: findings.append('Observed recovery point is close to or above the strictest RPO target'); recs.append('Shorten backup intervals and verify transaction consistency.')
        if not recs: recs.append('Maintain the current validation cadence and continue monitoring recovery evidence.')
        priorities=[{'service':'Database','priority':1,'criticality':'critical','reason':'Data integrity and persistence are prerequisites for downstream services.'},{'service':'Redis','priority':2,'criticality':'high','reason':'Restore cache and queue infrastructure after persistent data is available.'},{'service':'Backend API','priority':3,'criticality':'high','reason':'Application services depend on database and cache readiness.'},{'service':'Frontend & Gateway','priority':4,'criticality':'medium','reason':'Restore user access after backend health checks pass.'}]
        metrics={'sample_size':len(sample),'failed':len(failed),'warnings':len(warning),'average_rto_seconds':round(avg_rto,2),'average_rpo_seconds':round(avg_rpo,2),'latest_validated_backup_age_hours':round(backup_age_hours,2),'policy_max_backup_age_hours':max_age,'rto_target_seconds':rto_target,'rpo_target_seconds':rpo_target,'active_validation_policies':len(policies),'recovery_plans':len(plans)}
        row=DRRiskAssessment(readiness_score=readiness,failure_probability=failure_probability,rto_breach_probability=rto_breach,rpo_breach_probability=rpo_breach,risk_level=level,forecast_window_hours=window_hours,findings=findings,recommendations=recs,service_priorities=priorities,metrics=metrics)
        db.add(row);db.commit();db.refresh(row)
        return DRIntelligence.serialize(row)

    @staticmethod
    def serialize(row):
        return {c.name:getattr(row,c.name) for c in row.__table__.columns}

    @staticmethod
    def overview(db):
        latest=db.query(DRRiskAssessment).order_by(DRRiskAssessment.id.desc()).first()
        history=db.query(DRRiskAssessment).order_by(DRRiskAssessment.id.desc()).limit(30).all()
        return {'latest':DRIntelligence.serialize(latest) if latest else None,'history':[DRIntelligence.serialize(x) for x in history],'assessments':db.query(DRRiskAssessment).count()}
