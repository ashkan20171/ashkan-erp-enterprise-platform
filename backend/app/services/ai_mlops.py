from datetime import datetime
from backend.app.models.ai_mlops import AIModelVersion, AIModelDeployment, AIModelEvaluation

class AIMLOpsService:
    @staticmethod
    def overview(db):
        versions = db.query(AIModelVersion).count()
        production = db.query(AIModelDeployment).filter(AIModelDeployment.environment == 'production', AIModelDeployment.status == 'active').count()
        canary = db.query(AIModelDeployment).filter(AIModelDeployment.strategy == 'canary', AIModelDeployment.status == 'active').count()
        shadow = db.query(AIModelDeployment).filter(AIModelDeployment.strategy == 'shadow', AIModelDeployment.status == 'active').count()
        rollbacks = db.query(AIModelDeployment).filter(AIModelDeployment.status == 'rolled_back').count()
        evaluations = db.query(AIModelEvaluation).count()
        latest = db.query(AIModelEvaluation).order_by(AIModelEvaluation.id.desc()).first()
        return {'versions': versions, 'production_deployments': production, 'canary_deployments': canary,
                'shadow_deployments': shadow, 'rollbacks': rollbacks, 'evaluations': evaluations,
                'latest_score': latest.overall_score if latest else 0,
                'latest_decision': latest.decision if latest else 'none'}

    @staticmethod
    def register_version(db, payload, creator='AI Platform'):
        item = AIModelVersion(model_id=payload.get('model_id'), version=payload.get('version','1.0.0'),
            artifact_uri=payload.get('artifact_uri',''), status='registered', created_by=creator)
        db.add(item); db.commit(); db.refresh(item); return item

    @staticmethod
    def promote(db, item, target='candidate'):
        if target not in {'candidate','approved'}: raise ValueError('Invalid promotion target')
        if target == 'approved' and item.evaluation_score < 70:
            raise ValueError('Model version requires evaluation score >= 70 before approval')
        item.status = target; db.commit(); db.refresh(item); return item

    @staticmethod
    def evaluate(db, payload):
        accuracy=float(payload.get('accuracy',0)); safety=float(payload.get('safety',0)); latency=float(payload.get('latency_ms',0)); drift=float(payload.get('drift_score',0))
        latency_score=max(0, min(100, 100 - max(0, latency-100)/10))
        drift_score=max(0, 100-drift)
        overall=round(accuracy*0.35 + safety*0.30 + latency_score*0.15 + drift_score*0.20, 2)
        decision='promote' if overall >= 85 and drift < 25 and safety >= 80 else ('review' if overall >= 65 else 'reject')
        item=AIModelEvaluation(model_id=payload.get('model_id'), version_id=int(payload.get('version_id')), accuracy=accuracy, safety=safety, latency_ms=latency, drift_score=drift, overall_score=overall, decision=decision, metrics=payload.get('metrics',{}))
        db.add(item)
        version=db.get(AIModelVersion,item.version_id)
        if version: version.evaluation_score=overall
        db.commit(); db.refresh(item); return item

    @staticmethod
    def deploy(db, payload):
        version=db.get(AIModelVersion,int(payload.get('version_id')))
        if not version: raise ValueError('Model version not found')
        environment=payload.get('environment','staging'); strategy=payload.get('strategy','standard'); traffic=float(payload.get('traffic_percent',100))
        if environment == 'production' and version.status not in {'approved','deployed'}:
            raise ValueError('Only approved model versions can enter production')
        if strategy == 'canary' and not (0 < traffic < 100): raise ValueError('Canary traffic must be between 0 and 100')
        if strategy in {'standard','blue-green'}: traffic=100
        item=AIModelDeployment(model_id=version.model_id, version_id=version.id, environment=environment, strategy=strategy, traffic_percent=traffic, status='active')
        if environment == 'production': version.status='deployed'
        db.add(item); db.commit(); db.refresh(item); return item

    @staticmethod
    def rollback(db, deployment):
        deployment.status='rolled_back'
        version=db.get(AIModelVersion,deployment.version_id)
        if version and version.status == 'deployed': version.status='approved'
        db.commit(); db.refresh(deployment); return deployment
