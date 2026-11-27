from datetime import datetime
from backend.app.models.ai_operations import AIDecision
from backend.app.models.ai_autonomy import AIAutonomyPolicy, AIAutonomyAction
from app.services.ai_operations import AIOperations

class AIAutonomy:
    @staticmethod
    def evaluate(db, action_type: str, risk_score: float, confidence: float):
        policies = db.query(AIAutonomyPolicy).filter(AIAutonomyPolicy.enabled == True).all()
        matches = [p for p in policies if p.action_type in (action_type, '*')]
        if not matches:
            return {'allowed': False, 'requires_human': True, 'reason': 'No enabled autonomy policy exists.'}
        p = sorted(matches, key=lambda x: x.max_risk_score)[0]
        allowed = risk_score <= p.max_risk_score and confidence >= p.min_confidence
        return {'allowed': allowed and not p.require_human, 'requires_human': p.require_human or not allowed,
                'policy_id': p.id, 'reason': 'Policy approved' if allowed else 'Risk/confidence guardrail blocked autonomous execution'}

    @staticmethod
    def overview(db):
        analysis = AIOperations.analyze(db)
        policies = db.query(AIAutonomyPolicy).filter(AIAutonomyPolicy.enabled == True).count()
        actions = db.query(AIAutonomyAction).count()
        autonomous = db.query(AIAutonomyAction).filter(AIAutonomyAction.status == 'approved').count()
        human = db.query(AIAutonomyAction).filter(AIAutonomyAction.status == 'human_required').count()
        return {'generated_at': datetime.utcnow().isoformat(), 'risk_score': analysis['risk_score'],
                'confidence': analysis['confidence'], 'enabled_policies': policies, 'actions': actions,
                'autonomous_actions': autonomous, 'human_required': human,
                'recommendations': analysis['recommendations']}

    @staticmethod
    def simulate(db, payload):
        analysis = AIOperations.analyze(db)
        action = payload.get('action_type', 'monitor')
        risk = float(payload.get('risk_score', analysis['risk_score']))
        confidence = float(payload.get('confidence', analysis['confidence']))
        guardrail = AIAutonomy.evaluate(db, action, risk, confidence)
        item = AIAutonomyAction(action_type=action, status='approved' if guardrail['allowed'] else 'human_required',
                                risk_score=risk, confidence=confidence, guardrail_result=guardrail,
                                result={'mode':'pre_execution_simulation','safe':guardrail['allowed']})
        db.add(item); db.commit(); db.refresh(item)
        return {'id': item.id, 'action_type': action, 'risk_score': risk, 'confidence': confidence,
                'guardrail': guardrail, 'status': item.status}

    @staticmethod
    def policies(db):
        return [{'id':p.id,'name':p.name,'action_type':p.action_type,'max_risk_score':p.max_risk_score,
                 'min_confidence':p.min_confidence,'require_human':p.require_human,'enabled':p.enabled}
                for p in db.query(AIAutonomyPolicy).order_by(AIAutonomyPolicy.id).all()]
