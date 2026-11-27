from backend.app.models.ai_serving import AIServiceEndpoint, AIServingProbe, AIServingAction

class AIServingService:
    @staticmethod
    def overview(db):
        total=db.query(AIServiceEndpoint).count()
        active=db.query(AIServiceEndpoint).filter(AIServiceEndpoint.enabled.is_(True)).count()
        healthy=db.query(AIServiceEndpoint).filter(AIServiceEndpoint.status=='healthy').count()
        incidents=db.query(AIServingProbe).filter(AIServingProbe.health=='critical').count()
        actions=db.query(AIServingAction).count()
        latest=db.query(AIServingProbe).order_by(AIServingProbe.id.desc()).first()
        return {'endpoints':total,'active':active,'healthy':healthy,'critical_probes':incidents,'actions':actions,'latest_latency_ms':round(latest.latency_ms,2) if latest else 0,'latest_error_rate':round(latest.error_rate,2) if latest else 0}

    @staticmethod
    def create(db,payload):
        traffic=float(payload.get('traffic_percent',100))
        if not 1 <= traffic <= 100: raise ValueError('Traffic must be between 1 and 100 percent')
        replicas=int(payload.get('replicas',1))
        if replicas < 1: raise ValueError('Replicas must be at least 1')
        x=AIServiceEndpoint(name=payload.get('name','AI Serving Endpoint'),model_id=payload.get('model_id'),version_id=payload.get('version_id'),environment=payload.get('environment','production'),strategy=payload.get('strategy','standard'),traffic_percent=traffic,replicas=replicas,status='healthy',enabled=True,endpoint_url=payload.get('endpoint_url'))
        db.add(x); db.commit(); db.refresh(x); return x

    @staticmethod
    def probe(db,x,payload):
        latency=float(payload.get('latency_ms',0)); error=float(payload.get('error_rate',0)); saturation=float(payload.get('saturation',0))
        if min(latency,error,saturation) < 0: raise ValueError('Metrics cannot be negative')
        if error >= 10 or saturation >= 95 or latency >= 2000: health='critical'
        elif error >= 3 or saturation >= 80 or latency >= 1000: health='warning'
        else: health='healthy'
        p=AIServingProbe(endpoint_id=x.id,latency_ms=latency,error_rate=error,saturation=saturation,health=health,metrics=payload.get('metrics',{}))
        x.status=health
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def scale(db,x,replicas):
        replicas=int(replicas)
        if not 1 <= replicas <= 100: raise ValueError('Replicas must be between 1 and 100')
        x.replicas=replicas
        a=AIServingAction(endpoint_id=x.id,action='scale',detail=f'Replicas changed to {replicas}')
        db.add(a); db.commit(); db.refresh(a); return x,a

    @staticmethod
    def set_traffic(db,x,traffic):
        traffic=float(traffic)
        if not 0 <= traffic <= 100: raise ValueError('Traffic must be between 0 and 100 percent')
        x.traffic_percent=traffic
        if traffic == 0: x.enabled=False
        a=AIServingAction(endpoint_id=x.id,action='traffic_shift',detail=f'Traffic set to {traffic}%')
        db.add(a); db.commit(); db.refresh(a); return x,a

    @staticmethod
    def toggle(db,x):
        x.enabled=not x.enabled
        x.status='healthy' if x.enabled else 'disabled'
        a=AIServingAction(endpoint_id=x.id,action='enable' if x.enabled else 'disable',detail='Endpoint state changed')
        db.add(a); db.commit(); db.refresh(a); return x

    @staticmethod
    def rollback(db,x):
        x.status='rolled_back'; x.enabled=False; x.traffic_percent=0
        a=AIServingAction(endpoint_id=x.id,action='rollback',detail='Serving endpoint traffic disabled for rollback')
        db.add(a); db.commit(); db.refresh(a); return x
