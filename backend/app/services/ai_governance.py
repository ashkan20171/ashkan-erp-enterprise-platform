from datetime import datetime
from backend.app.models.ai_governance import AIGovernancePolicy, AIDecisionReview
from app.services.ai_operations import AIOperations

class AIGovernance:
    @staticmethod
    def policies(db):
        return db.query(AIGovernancePolicy).order_by(AIGovernancePolicy.id).all()

    @staticmethod
    def evaluate(db, action_type, risk_score, confidence):
        policies = [p for p in AIGovernance.policies(db) if p.enabled and p.action_type in (action_type, '*')]
        if not policies:
            return {'allowed': False, 'requires_human': True, 'explainability_required': True, 'reason': 'No enabled governance policy exists.'}
        policy = sorted(policies, key=lambda x: x.max_risk_score)[0]
        risk_ok = float(risk_score) <= policy.max_risk_score
        confidence_ok = float(confidence) >= policy.min_confidence
        allowed = risk_ok and confidence_ok and not policy.human_approval_required
        return {
            'policy_id': policy.id,
            'allowed': allowed,
            'requires_human': policy.human_approval_required or not (risk_ok and confidence_ok),
            'explainability_required': policy.explainability_required,
            'risk_ok': risk_ok,
            'confidence_ok': confidence_ok,
            'reason': 'Governance checks passed' if risk_ok and confidence_ok else 'Governance guardrail blocked autonomous execution'
        }

    @staticmethod
    def explain(db, action_type='monitor', risk_score=None, confidence=None):
        analysis = AIOperations.analyze(db)
        risk = float(analysis['risk_score'] if risk_score is None else risk_score)
        conf = float(analysis['confidence'] if confidence is None else confidence)
        guardrail = AIGovernance.evaluate(db, action_type, risk, conf)
        factors = [
            {'factor': 'risk', 'value': risk, 'impact': 'high' if risk >= 70 else 'medium' if risk >= 40 else 'low'},
            {'factor': 'confidence', 'value': conf, 'impact': 'high' if conf < 60 else 'medium' if conf < 80 else 'low'},
            {'factor': 'process_signals', 'value': len(analysis.get('recommendations', [])), 'impact': 'medium' if analysis.get('recommendations') else 'low'},
        ]
        explanation = {'summary': 'AI decision generated from process risk, confidence and active governance policy.', 'factors': factors, 'recommendations': analysis.get('recommendations', [])}
        return {'action_type': action_type, 'risk_score': risk, 'confidence': conf, 'guardrail': guardrail, 'explanation': explanation}

    @staticmethod
    def record_review(db, payload, reviewer=None):
        item = AIDecisionReview(action_type=payload.get('action_type', 'monitor'), decision=payload.get('decision', 'reviewed'), risk_score=float(payload.get('risk_score', 0)), confidence=float(payload.get('confidence', 0)), explanation=payload.get('explanation', {}), feedback=payload.get('feedback'), reviewer=reviewer)
        db.add(item); db.commit(); db.refresh(item)
        return item

    @staticmethod
    def overview(db):
        analysis = AIOperations.analyze(db)
        policies = db.query(AIGovernancePolicy).filter(AIGovernancePolicy.enabled == True).count()
        reviews = db.query(AIDecisionReview).count()
        accepted = db.query(AIDecisionReview).filter(AIDecisionReview.decision.in_(['approved','accepted'])).count()
        rejected = db.query(AIDecisionReview).filter(AIDecisionReview.decision.in_(['rejected','denied'])).count()
        return {'generated_at': datetime.utcnow().isoformat(), 'risk_score': analysis['risk_score'], 'confidence': analysis['confidence'], 'active_policies': policies, 'reviews': reviews, 'accepted': accepted, 'rejected': rejected, 'recommendations': analysis.get('recommendations', [])}
