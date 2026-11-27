from backend.app.models.ai_serving import AIServiceEndpoint, AIServingAction, AIServingProbe
from backend.app.models.ai_serving_reliability import AIServingReliabilityPolicy, AIServingSLO, AIServingIncident, AIServingFailover

class AIServingReliability:
    @staticmethod
    def overview(db):
        policies=db.query(AIServingReliabilityPolicy).filter(AIServingReliabilityPolicy.enabled.is_(True)).count()
        slos=db.query(AIServingSLO).count(); incidents=db.query(AIServingIncident).filter(AIServingIncident.status=='open').count()
        critical=db.query(AIServingIncident).filter(AIServingIncident.severity=='critical', AIServingIncident.status=='open').count()
        breakers=db.query(AIServingFailover).filter(AIServingFailover.circuit_state=='open').count()
        autoscale=db.query(AIServingAction).filter(AIServingAction.action.in_(['autoscale_up','autoscale_down'])).count()
        return {'policies':policies,'slos':slos,'open_incidents':incidents,'critical_incidents':critical,'open_circuits':breakers,'autoscale_actions':autoscale}

    @staticmethod
    def policy(db, endpoint_id, payload):
        if not db.get(AIServiceEndpoint, endpoint_id): raise ValueError('Endpoint not found')
        lo=int(payload.get('min_replicas',1)); hi=int(payload.get('max_replicas',10))
        if lo < 1 or hi < lo or hi > 100: raise ValueError('Invalid replica range')
        p=db.query(AIServingReliabilityPolicy).filter_by(endpoint_id=endpoint_id).first()
        if not p: p=AIServingReliabilityPolicy(endpoint_id=endpoint_id); db.add(p)
        p.min_replicas=lo; p.max_replicas=hi; p.target_latency_ms=float(payload.get('target_latency_ms',800)); p.target_error_rate=float(payload.get('target_error_rate',2)); p.target_saturation=float(payload.get('target_saturation',70)); p.scale_up_step=max(1,int(payload.get('scale_up_step',1))); p.scale_down_step=max(1,int(payload.get('scale_down_step',1))); p.enabled=bool(payload.get('enabled',True))
        db.commit(); db.refresh(p); return p

    @staticmethod
    def autoscale(db, endpoint_id, metrics):
        x=db.get(AIServiceEndpoint, endpoint_id); p=db.query(AIServingReliabilityPolicy).filter_by(endpoint_id=endpoint_id,enabled=True).first()
        if not x or not p: raise ValueError('Endpoint or autoscaling policy not found')
        latency=float(metrics.get('latency_ms',0)); error=float(metrics.get('error_rate',0)); saturation=float(metrics.get('saturation',0)); current=x.replicas
        scale_up = latency > p.target_latency_ms or error > p.target_error_rate or saturation > p.target_saturation
        scale_down = latency < p.target_latency_ms*0.55 and error < p.target_error_rate*0.5 and saturation < p.target_saturation*0.45
        if scale_up: desired=min(p.max_replicas,current+p.scale_up_step); action='autoscale_up'
        elif scale_down: desired=max(p.min_replicas,current-p.scale_down_step); action='autoscale_down'
        else: desired=current; action='autoscale_hold'
        if desired != current:
            x.replicas=desired; db.add(AIServingAction(endpoint_id=x.id,action=action,detail=f'Autoscaler changed replicas {current} -> {desired}'))
        db.commit(); db.refresh(x)
        return {'endpoint_id':x.id,'previous_replicas':current,'desired_replicas':desired,'action':action,'metrics':{'latency_ms':latency,'error_rate':error,'saturation':saturation}}

    @staticmethod
    def slo(db, endpoint_id, payload):
        if not db.get(AIServiceEndpoint, endpoint_id): raise ValueError('Endpoint not found')
        s=db.query(AIServingSLO).filter_by(endpoint_id=endpoint_id).first()
        if not s: s=AIServingSLO(endpoint_id=endpoint_id); db.add(s)
        s.availability_target=float(payload.get('availability_target',99.9)); s.latency_target_ms=float(payload.get('latency_target_ms',800)); s.error_budget_percent=max(0,float(payload.get('error_budget_percent',max(0,100-s.availability_target))))
        s.current_error_rate=float(payload.get('current_error_rate',0)); s.current_latency_ms=float(payload.get('current_latency_ms',0))
        s.compliance='critical' if s.current_error_rate > s.error_budget_percent*2 or s.current_latency_ms > s.latency_target_ms*2 else ('warning' if s.current_error_rate > s.error_budget_percent or s.current_latency_ms > s.latency_target_ms else 'healthy')
        db.commit(); db.refresh(s); return s

    @staticmethod
    def incident(db, endpoint_id, payload):
        if not db.get(AIServiceEndpoint, endpoint_id): raise ValueError('Endpoint not found')
        i=AIServingIncident(endpoint_id=endpoint_id,severity=payload.get('severity','medium'),category=payload.get('category','reliability'),detail=payload.get('detail',''))
        db.add(i); db.commit(); db.refresh(i); return i

    @staticmethod
    def resolve_incident(db, incident_id):
        i=db.get(AIServingIncident, incident_id)
        if not i: raise ValueError('Incident not found')
        i.status='resolved'; db.commit(); db.refresh(i); return i

    @staticmethod
    def circuit(db, endpoint_id, payload):
        if not db.get(AIServiceEndpoint, endpoint_id): raise ValueError('Endpoint not found')
        f=db.query(AIServingFailover).filter_by(endpoint_id=endpoint_id).first()
        if not f: f=AIServingFailover(endpoint_id=endpoint_id); db.add(f)
        if 'fallback_endpoint_id' in payload: f.fallback_endpoint_id=payload.get('fallback_endpoint_id')
        if 'failure_threshold' in payload: f.failure_threshold=max(1,int(payload.get('failure_threshold',3)))
        if 'consecutive_failures' in payload: f.consecutive_failures=max(0,int(payload.get('consecutive_failures',0)))
        f.enabled=bool(payload.get('enabled',True))
        if f.enabled and f.consecutive_failures >= f.failure_threshold: f.circuit_state='open'
        elif not f.enabled: f.circuit_state='disabled'
        else: f.circuit_state='closed'
        db.commit(); db.refresh(f); return f
