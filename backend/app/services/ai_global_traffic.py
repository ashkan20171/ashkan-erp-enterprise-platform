from backend.app.models.ai_global_traffic import AIGlobalRegion, AIGlobalTrafficPolicy, AIGlobalTrafficEvent

class AIGlobalTraffic:
    @staticmethod
    def overview(db):
        regions=db.query(AIGlobalRegion).all(); active=[r for r in regions if r.enabled]
        healthy=[r for r in active if r.health=='healthy']
        return {'regions':len(regions),'active_regions':len(active),'healthy_regions':len(healthy),'degraded_regions':len([r for r in active if r.health=='warning']),'critical_regions':len([r for r in active if r.health=='critical']),'policies':db.query(AIGlobalTrafficPolicy).filter(AIGlobalTrafficPolicy.active.is_(True)).count(),'events':db.query(AIGlobalTrafficEvent).count(),'primary_region':next((r.id for r in active if r.weight>=99), None)}

    @staticmethod
    def register_region(db,payload):
        name=str(payload.get('name','')).strip(); code=str(payload.get('code','')).strip().lower()
        if not name or not code: raise ValueError('Region name and code are required')
        if db.query(AIGlobalRegion).filter((AIGlobalRegion.name==name)|(AIGlobalRegion.code==code)).first(): raise ValueError('Region already exists')
        r=AIGlobalRegion(name=name,code=code,endpoint_id=payload.get('endpoint_id'),weight=float(payload.get('weight',0)),capacity=float(payload.get('capacity',100)),enabled=bool(payload.get('enabled',True)),country=str(payload.get('country','')).strip().lower(),continent=str(payload.get('continent','')).strip().lower(),latitude=float(payload.get('latitude',0)),longitude=float(payload.get('longitude',0)))
        db.add(r); db.commit(); db.refresh(r); return r

    @staticmethod
    def probe(db,region_id,payload):
        r=db.get(AIGlobalRegion,region_id)
        if not r: raise ValueError('Region not found')
        r.latency_ms=float(payload.get('latency_ms',r.latency_ms)); r.error_rate=float(payload.get('error_rate',r.error_rate)); r.capacity=float(payload.get('capacity',r.capacity))
        if r.error_rate>=10 or r.capacity<15 or r.latency_ms>=2000: r.health='critical'
        elif r.error_rate>=5 or r.capacity<30 or r.latency_ms>=1200: r.health='warning'
        else: r.health='healthy'
        db.commit(); db.refresh(r); return r

    @staticmethod
    def policy(db,payload):
        name=str(payload.get('name','Global AI Traffic Policy')).strip(); p=AIGlobalTrafficPolicy(name=name,strategy=payload.get('strategy','weighted'),health_threshold=float(payload.get('health_threshold',80)),latency_threshold_ms=float(payload.get('latency_threshold_ms',1200)),error_threshold=float(payload.get('error_threshold',5)),failover_enabled=bool(payload.get('failover_enabled',True)),active=bool(payload.get('active',True)))
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def route(db,policy_id=None):
        p=db.get(AIGlobalTrafficPolicy,policy_id) if policy_id else db.query(AIGlobalTrafficPolicy).filter(AIGlobalTrafficPolicy.active.is_(True)).order_by(AIGlobalTrafficPolicy.id.desc()).first()
        regions=[r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all()]
        if not regions: raise ValueError('No active regions')
        if p and p.failover_enabled:
            for r in regions:
                if r.health=='critical' or r.latency_ms>p.latency_threshold_ms or r.error_rate>p.error_threshold: r.weight=0
        candidates=[r for r in regions if r.health!='critical' and r.capacity>0]
        if not candidates: raise ValueError('No healthy region available')
        if p and p.strategy=='latency': candidates.sort(key=lambda r:r.latency_ms)
        elif p and p.strategy=='capacity': candidates.sort(key=lambda r:r.capacity,reverse=True)
        else: candidates.sort(key=lambda r:r.weight,reverse=True)
        winner=candidates[0]; total=sum(max(0,r.weight) for r in candidates)
        if p and p.strategy=='weighted' and total>0:
            for r in candidates: r.weight=round(max(0,r.weight)/total*100,2)
        else:
            for r in candidates: r.weight=0
            winner.weight=100
        event=AIGlobalTrafficEvent(region_id=winner.id,action='route_selected',to_region_id=winner.id,detail=f'Global traffic routed to {winner.name}',metrics={'strategy':p.strategy if p else 'weighted','latency_ms':winner.latency_ms,'error_rate':winner.error_rate})
        db.add(event); db.commit(); db.refresh(winner); return {'selected_region':winner.id,'selected_name':winner.name,'strategy':p.strategy if p else 'weighted','regions':[{'id':r.id,'name':r.name,'weight':r.weight,'health':r.health} for r in candidates]}

    @staticmethod
    def failover(db,from_region_id):
        src=db.get(AIGlobalRegion,from_region_id)
        if not src: raise ValueError('Source region not found')
        src.weight=0; candidates=[r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True),AIGlobalRegion.id!=from_region_id).all() if r.health!='critical' and r.capacity>0]
        if not candidates: raise ValueError('No failover region available')
        target=max(candidates,key=lambda r:(r.capacity,-r.latency_ms))
        for r in candidates:r.weight=0
        target.weight=100
        e=AIGlobalTrafficEvent(region_id=target.id,action='failover',from_region_id=src.id,to_region_id=target.id,detail=f'Global failover {src.name} -> {target.name}',metrics={'source_health':src.health,'target_health':target.health})
        db.add(e); db.commit(); return {'from_region':src.name,'to_region':target.name,'status':'failed_over'}
