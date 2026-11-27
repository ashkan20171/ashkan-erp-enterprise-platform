from backend.app.models.ai_global_traffic import AIGlobalRegion
from backend.app.models.ai_edge_gateway import AIEdgeGatewayPolicy, AIEdgeGatewayDecision, AIEdgeGatewayEvent

class AIEdgeGateway:
    @staticmethod
    def overview(db):
        regions = db.query(AIGlobalRegion).all()
        active = [r for r in regions if r.enabled and r.health != 'critical']
        return {
            'regions': len(regions), 'edge_regions': len(active),
            'healthy_regions': len([r for r in active if r.health == 'healthy']),
            'policies': db.query(AIEdgeGatewayPolicy).filter(AIEdgeGatewayPolicy.active.is_(True)).count(),
            'decisions': db.query(AIEdgeGatewayDecision).count(),
            'events': db.query(AIEdgeGatewayEvent).count(),
            'dns_ttl_seconds': (db.query(AIEdgeGatewayPolicy).filter(AIEdgeGatewayPolicy.active.is_(True)).order_by(AIEdgeGatewayPolicy.id.desc()).first() or AIEdgeGatewayPolicy(dns_ttl_seconds=30)).dns_ttl_seconds,
        }

    @staticmethod
    def create_policy(db, payload):
        p = AIEdgeGatewayPolicy(
            name=str(payload.get('name','Global Edge Gateway Policy')).strip(),
            strategy=payload.get('strategy','geo_latency'),
            dns_ttl_seconds=max(5, min(int(payload.get('dns_ttl_seconds',30)), 3600)),
            health_threshold=float(payload.get('health_threshold',80)),
            latency_threshold_ms=float(payload.get('latency_threshold_ms',1200)),
            failover_enabled=bool(payload.get('failover_enabled',True)),
            edge_enabled=bool(payload.get('edge_enabled',True)),
            active=bool(payload.get('active',True)),
        )
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def resolve(db, payload):
        p = db.get(AIEdgeGatewayPolicy, payload.get('policy_id')) if payload.get('policy_id') else db.query(AIEdgeGatewayPolicy).filter(AIEdgeGatewayPolicy.active.is_(True)).order_by(AIEdgeGatewayPolicy.id.desc()).first()
        regions = [r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all() if r.health != 'critical' and r.capacity > 0]
        if not regions: raise ValueError('No healthy edge region available')
        country = str(payload.get('client_country','')).strip().lower()
        client_region = str(payload.get('client_region','')).strip().lower()
        strategy = p.strategy if p else 'geo_latency'
        scored=[]
        for r in regions:
            score=0.0; reasons=[]
            rc=str(r.country or '').lower(); rn=str(r.name).lower(); code=str(r.code).lower()
            if country and rc == country: score += 500; reasons.append('geo_country')
            if client_region and (client_region == code or client_region == rn): score += 350; reasons.append('region_affinity')
            health={'healthy':100,'warning':55}.get(r.health,0)
            latency=max(0,100-min(float(r.latency_ms),2000)/20)
            capacity=max(0,min(float(r.capacity),100))
            if strategy == 'geo': score += 5*health
            elif strategy == 'latency': score += latency*5 + health
            elif strategy == 'capacity': score += capacity*5 + health
            else: score += 3*latency + 2*capacity + 2*health
            scored.append((score,r,reasons))
        scored.sort(key=lambda x:x[0], reverse=True)
        score,winner,reasons=scored[0]
        dns_record=f"{winner.code}.ai.ashkan.local"
        db.add(AIEdgeGatewayDecision(policy_id=p.id if p else None, client_country=country, client_region=client_region, dns_record=dns_record, selected_region_id=winner.id, selected_region=winner.name, reason=','.join(reasons) or strategy, score=score, candidates=[{'id':r.id,'region':r.name,'code':r.code,'score':round(s,2),'health':r.health,'latency_ms':r.latency_ms,'capacity':r.capacity} for s,r,_ in scored]))
        db.add(AIEdgeGatewayEvent(action='dns_route', region_id=winner.id, detail=f'DNS route selected {winner.name}', metrics={'country':country,'strategy':strategy,'ttl':p.dns_ttl_seconds if p else 30}))
        db.commit()
        return {'selected_region':winner.id,'selected_name':winner.name,'dns_record':dns_record,'ttl':p.dns_ttl_seconds if p else 30,'strategy':strategy,'reason':','.join(reasons) or strategy,'candidates':[{'id':r.id,'name':r.name,'score':round(s,2),'health':r.health} for s,r,_ in scored]}

    @staticmethod
    def failover(db, region_id):
        region=db.get(AIGlobalRegion, region_id)
        if not region: raise ValueError('Region not found')
        region.enabled=False; region.weight=0
        candidates=[r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True), AIGlobalRegion.id != region_id).all() if r.health != 'critical']
        if not candidates: raise ValueError('No failover region available')
        target=max(candidates,key=lambda r:(100 if r.health=='healthy' else 50, r.capacity, -r.latency_ms))
        db.add(AIEdgeGatewayEvent(action='edge_failover',region_id=target.id,detail=f'Failover from {region.name} to {target.name}',metrics={'from_region':region.name,'to_region':target.name}))
        db.commit(); return {'status':'failed_over','from_region':region.name,'to_region':target.name,'dns_record':f'{target.code}.ai.ashkan.local'}
