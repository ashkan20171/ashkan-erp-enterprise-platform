from datetime import datetime
from backend.app.models.ai_lifecycle import AIModelLifecycle, AIDriftMonitor, AIIncident
from backend.app.models.ai_risk import AIModelRegistry, AIRiskFinding
from app.services.ai_operations import AIOperations

class AILifecycleService:
    @staticmethod
    def overview(db):
        models = db.query(AIModelRegistry).filter(AIModelRegistry.enabled == True).count()
        lifecycle = db.query(AIModelLifecycle).count()
        active = db.query(AIModelLifecycle).filter(AIModelLifecycle.status == 'production').count()
        drift_alerts = db.query(AIDriftMonitor).filter(AIDriftMonitor.status != 'healthy').count()
        open_incidents = db.query(AIIncident).filter(AIIncident.status != 'resolved').count()
        critical = db.query(AIIncident).filter(AIIncident.severity == 'critical', AIIncident.status != 'resolved').count()
        latest = db.query(AIDriftMonitor).order_by(AIDriftMonitor.id.desc()).first()
        return {'models': models, 'lifecycle_records': lifecycle, 'production_models': active,
                'drift_alerts': drift_alerts, 'open_incidents': open_incidents,
                'critical_incidents': critical, 'latest_drift': latest.drift_score if latest else 0,
                'latest_bias': latest.bias_score if latest else 0}

    @staticmethod
    def register_lifecycle(db, payload):
        item = AIModelLifecycle(model_id=payload.get('model_id'), version=payload.get('version','1.0.0'),
            owner=payload.get('owner','AI Governance'), status=payload.get('status','draft'),
            approval_status=payload.get('approval_status','pending'), deployment_environment=payload.get('deployment_environment','staging'))
        db.add(item); db.commit(); db.refresh(item); return item

    @staticmethod
    def approve_lifecycle(db, item, reviewer):
        item.approval_status='approved'; item.approved_by=reviewer
        if item.status == 'draft': item.status='approved'
        db.commit(); db.refresh(item); return item

    @staticmethod
    def deploy_lifecycle(db, item):
        if item.approval_status != 'approved':
            raise ValueError('Model lifecycle must be approved before deployment')
        item.status='production'; item.deployment_environment='production'; item.deployed_at=datetime.utcnow()
        db.commit(); db.refresh(item); return item

    @staticmethod
    def record_drift(db, payload):
        drift=float(payload.get('drift_score',0)); bias=float(payload.get('bias_score',0)); quality=float(payload.get('data_quality_score',100)); threshold=float(payload.get('threshold',30))
        status='critical' if max(drift,bias) >= max(70,threshold*2) or quality < 50 else ('warning' if max(drift,bias) >= threshold or quality < 75 else 'healthy')
        item=AIDriftMonitor(model_id=payload.get('model_id'), drift_score=drift, bias_score=bias, data_quality_score=quality, threshold=threshold, status=status, metrics=payload.get('metrics',{}))
        db.add(item)
        if status != 'healthy':
            db.add(AIRiskFinding(title=f'AI monitoring alert: {status}', category='drift', severity='high' if status=='critical' else 'medium', score=max(drift,bias,100-quality), details={'model_id':payload.get('model_id'),'drift_score':drift,'bias_score':bias,'data_quality_score':quality}))
        db.commit(); db.refresh(item); return item

    @staticmethod
    def continuous_scan(db):
        analysis=AIOperations.analyze(db)
        risk=float(analysis.get('risk_score',0)); confidence=float(analysis.get('confidence',0))
        drift=min(100, max(0, risk * 0.65 + (100-confidence) * 0.35))
        bias=min(100, max(0, (100-confidence) * 0.8))
        quality=max(0, 100 - risk * 0.35)
        item=AILifecycleService.record_drift(db, {'drift_score':drift,'bias_score':bias,'data_quality_score':quality,'threshold':30,'metrics':{'source':'continuous_scan','risk_score':risk,'confidence':confidence}})
        return {'status':item.status,'drift_score':item.drift_score,'bias_score':item.bias_score,'data_quality_score':item.data_quality_score,'risk_score':risk,'confidence':confidence,'scanned_at':datetime.utcnow().isoformat()}

    @staticmethod
    def create_incident(db, payload):
        item=AIIncident(model_id=payload.get('model_id'), title=payload.get('title','AI Incident'), category=payload.get('category','model'), severity=payload.get('severity','medium'), root_cause=payload.get('root_cause',''), containment=payload.get('containment',''), details=payload.get('details',{}))
        db.add(item); db.commit(); db.refresh(item); return item

    @staticmethod
    def resolve_incident(db, item):
        item.status='resolved'; item.resolved_at=datetime.utcnow(); db.commit(); db.refresh(item); return item
