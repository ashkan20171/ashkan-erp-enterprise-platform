from math import inf
from backend.app.models.ai_global_traffic import AIGlobalRegion
from backend.app.models.ai_global_load_balancing import AIGlobalLBPolicy, AIGlobalRoutingDecision

class AIGlobalLoadBalancing:
    @staticmethod
    def overview(db):
        regions=db.query(AIGlobalRegion).all()
        policies=db.query(AIGlobalLBPolicy).filter(AIGlobalLBPolicy.active.is_(True)).count()
        decisions=db.query(AIGlobalRoutingDecision).count()
        active=[r for r in regions if r.enabled]
        return {'regions':len(regions),'active_regions':len(active),'healthy_regions':len([r for r in active if r.health=='healthy']),'policies':policies,'routing_decisions':decisions,'active_active':len([r for r in active if r.weight>0])>1}

    @staticmethod
    def create_policy(db,payload):
        p=AIGlobalLBPolicy(name=str(payload.get('name','Global Active/Active Policy')).strip(),strategy=payload.get('strategy','geo_latency'),sticky_sessions=bool(payload.get('sticky_sessions',True)),active_active=bool(payload.get('active_active',True)),failback_enabled=bool(payload.get('failback_enabled',True)),latency_weight=float(payload.get('latency_weight',0.5)),capacity_weight=float(payload.get('capacity_weight',0.3)),health_weight=float(payload.get('health_weight',0.2)),active=bool(payload.get('active',True)))
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def route(db,payload):
        policy_id=payload.get('policy_id')
        p=db.get(AIGlobalLBPolicy,policy_id) if policy_id else db.query(AIGlobalLBPolicy).filter(AIGlobalLBPolicy.active.is_(True)).order_by(AIGlobalLBPolicy.id.desc()).first()
        regions=[r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all() if r.health!='critical' and r.capacity>0]
        if not regions: raise ValueError('No healthy active region available')
        source_region=str(payload.get('source_region','')).strip().lower(); source_country=str(payload.get('source_country','')).strip().lower(); preferred=str(payload.get('preferred_region','')).strip().lower()
        strategy=p.strategy if p else 'geo_latency'
        scored=[]
        for r in regions:
            name=r.name.lower(); code=r.code.lower()
            score=0.0
            reasons=[]
            if preferred and (preferred==code or preferred==name): score+=1000; reasons.append('preferred_region')
            if source_region and (source_region==code or source_region==name): score+=500; reasons.append('region_affinity')
            region_country=str(getattr(r,'country','') or '').lower()
            if source_country and region_country and source_country==region_country: score+=300; reasons.append('country_affinity')
            health_score={'healthy':100,'warning':60}.get(r.health,0)
            latency_score=max(0,100-min(float(r.latency_ms),2000)/20)
            capacity_score=max(0,min(float(r.capacity),100))
            weight_score=max(0,min(float(r.weight),100))
            if strategy=='geo': score += 300*(1 if source_country and region_country==source_country else 0)+health_score
            elif strategy=='latency': score += latency_score*5+health_score
            elif strategy=='capacity': score += capacity_score*5+health_score
            elif strategy=='weighted': score += weight_score*5+health_score
            else: score += (p.latency_weight if p else .5)*latency_score*5 + (p.capacity_weight if p else .3)*capacity_score*5 + (p.health_weight if p else .2)*health_score
            scored.append((score,r,reasons))
        scored.sort(key=lambda x:x[0],reverse=True); winner_score,winner,reasons=scored[0]
        if p and p.active_active:
            total=sum(max(0,s) for s,_,_ in scored)
            if total:
                for _,r,_ in scored: r.weight=round(max(0,next(s for s,rr,_ in scored if rr.id==r.id))/total*100,2)
        db.add(AIGlobalRoutingDecision(policy_id=p.id if p else None,source_region=source_region,source_country=source_country,selected_region_id=winner.id,selected_region=winner.name,reason=','.join(reasons) or strategy,score=winner_score,candidates=[{'region':r.name,'code':r.code,'score':round(s,2),'health':r.health,'latency_ms':r.latency_ms,'capacity':r.capacity} for s,r,_ in scored]))
        db.commit()
        return {'selected_region':winner.id,'selected_name':winner.name,'strategy':strategy,'reason':','.join(reasons) or strategy,'candidates':[{'id':r.id,'name':r.name,'score':round(s,2),'health':r.health,'weight':r.weight} for s,r,_ in scored]}

    @staticmethod
    def failback(db,region_id):
        target=db.get(AIGlobalRegion,region_id)
        if not target: raise ValueError('Region not found')
        if target.health=='critical' or not target.enabled: raise ValueError('Region is not eligible for failback')
        old=max([r for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True),AIGlobalRegion.id!=region_id).all()],key=lambda r:r.weight,default=None)
        for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all(): r.weight=0
        target.weight=100
        db.add(AIGlobalRoutingDecision(selected_region_id=target.id,selected_region=target.name,reason='manual_failback',score=100,candidates=[]))
        db.commit(); return {'status':'failed_back','from_region':old.name if old else None,'to_region':target.name}
