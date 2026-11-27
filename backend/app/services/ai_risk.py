from datetime import datetime
from backend.app.models.ai_risk import AIModelRegistry, AIRiskFinding, AIEvaluationRun
from app.services.ai_governance import AIGovernance
from app.services.ai_operations import AIOperations

class AIRiskService:
    @staticmethod
    def scan(db):
        analysis = AIOperations.analyze(db)
        risk = float(analysis.get('risk_score', 0)); confidence = float(analysis.get('confidence', 0))
        findings=[]
        if risk >= 70: findings.append(('High AI operational risk','operational','high',risk))
        elif risk >= 40: findings.append(('Elevated AI operational risk','operational','medium',risk))
        if confidence < 60: findings.append(('Low decision confidence','model','high',100-confidence))
        if db.query(AIRiskFinding).filter(AIRiskFinding.status=='open').count() == 0 and not findings:
            findings.append(('Continuous AI governance scan passed','compliance','low',10))
        for title,cat,sev,score in findings:
            db.add(AIRiskFinding(title=title,category=cat,severity=sev,score=score,details={'risk_score':risk,'confidence':confidence,'recommendations':analysis.get('recommendations',[])}))
        db.commit()
        return {'risk_score':risk,'confidence':confidence,'findings':len(findings),'recommendations':analysis.get('recommendations',[]),'scanned_at':datetime.utcnow().isoformat()}

    @staticmethod
    def overview(db):
        scan=AIRiskService.scan(db)
        models=db.query(AIModelRegistry).filter(AIModelRegistry.enabled==True).count()
        open_findings=db.query(AIRiskFinding).filter(AIRiskFinding.status=='open').count()
        evaluations=db.query(AIEvaluationRun).count()
        return {**scan,'models':models,'open_findings':open_findings,'evaluations':evaluations}

    @staticmethod
    def register_model(db,payload):
        item=AIModelRegistry(name=payload.get('name','AI Model'),provider=payload.get('provider','Internal'),model_name=payload.get('model_name','unknown'),environment=payload.get('environment','production'),data_classification=payload.get('data_classification','internal'),risk_score=float(payload.get('risk_score',0)),enabled=bool(payload.get('enabled',True)))
        db.add(item); db.commit(); db.refresh(item); return item

    @staticmethod
    def evaluate(db,payload):
        model_id=payload.get('model_id'); accuracy=float(payload.get('accuracy_score',0)); safety=float(payload.get('safety_score',0)); explainability=float(payload.get('explainability_score',0)); drift=float(payload.get('drift_score',0))
        overall=max(0,min(100,(accuracy+safety+explainability+(100-drift))/4))
        result={'overall_score':overall,'status':'pass' if overall>=70 and drift<30 else 'review','threshold':70}
        item=AIEvaluationRun(model_id=model_id,accuracy_score=accuracy,safety_score=safety,explainability_score=explainability,drift_score=drift,result=result)
        db.add(item); db.commit(); db.refresh(item); return item
