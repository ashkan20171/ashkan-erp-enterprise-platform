from backend.app.models.ai_experiments import AIExperiment, AIExperimentRun

class AIExperimentService:
    @staticmethod
    def overview(db):
        total=db.query(AIExperiment).count()
        running=db.query(AIExperiment).filter(AIExperiment.status=='running').count()
        completed=db.query(AIExperiment).filter(AIExperiment.status=='completed').count()
        rollbacks=db.query(AIExperimentRun).filter(AIExperimentRun.decision=='auto_rollback').count()
        latest=db.query(AIExperimentRun).order_by(AIExperimentRun.id.desc()).first()
        return {'experiments':total,'running':running,'completed':completed,'auto_rollbacks':rollbacks,
                'latest_decision':latest.decision if latest else 'none',
                'latest_delta':round((latest.challenger_score-latest.champion_score),2) if latest else 0}

    @staticmethod
    def create(db,payload):
        traffic=float(payload.get('traffic_percent',10))
        if not 1 <= traffic <= 50: raise ValueError('Challenger traffic must be between 1 and 50 percent')
        if payload.get('champion_version_id') == payload.get('challenger_version_id'): raise ValueError('Champion and challenger must be different versions')
        x=AIExperiment(name=payload.get('name','AI Experiment'),model_id=payload.get('model_id'),champion_version_id=payload.get('champion_version_id'),challenger_version_id=payload.get('challenger_version_id'),status='draft',traffic_percent=traffic,auto_rollback=bool(payload.get('auto_rollback',True)))
        db.add(x); db.commit(); db.refresh(x); return x

    @staticmethod
    def start(db,x):
        if not x.champion_version_id or not x.challenger_version_id: raise ValueError('Champion and challenger versions are required')
        x.status='running'; db.commit(); db.refresh(x); return x

    @staticmethod
    def stop(db,x):
        x.status='completed'; db.commit(); db.refresh(x); return x

    @staticmethod
    def run(db,x,payload):
        if x.status != 'running': raise ValueError('Experiment must be running')
        cs=float(payload.get('champion_score',0)); hs=float(payload.get('challenger_score',0))
        cl=float(payload.get('champion_latency_ms',0)); hl=float(payload.get('challenger_latency_ms',0))
        delta=hs-cs
        decision='promote_challenger' if delta >= 5 and hl <= cl*1.15 else ('auto_rollback' if x.auto_rollback and (delta <= -5 or hl > cl*1.5) else 'monitor')
        r=AIExperimentRun(experiment_id=x.id,champion_score=cs,challenger_score=hs,champion_latency_ms=cl,challenger_latency_ms=hl,decision=decision,metrics=payload.get('metrics',{}))
        db.add(r)
        if decision=='auto_rollback': x.status='rolled_back'
        elif decision=='promote_challenger': x.status='completed'
        db.commit(); db.refresh(r); return r
