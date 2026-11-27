from datetime import datetime, timedelta
from backend.app.models.ai_global_traffic import AIGlobalRegion, AIGlobalTrafficEvent
from backend.app.models.ai_self_healing import AISelfHealingPolicy, AISelfHealingIncident

class AISelfHealing:
    @staticmethod
    def overview(db):
        return {'policies':db.query(AISelfHealingPolicy).count(),'enabled_policies':db.query(AISelfHealingPolicy).filter(AISelfHealingPolicy.enabled.is_(True)).count(),'open_incidents':db.query(AISelfHealingIncident).filter(AISelfHealingIncident.status.in_(['detected','awaiting_approval','failed_over'])).count(),'failed_over':db.query(AISelfHealingIncident).filter(AISelfHealingIncident.status=='failed_over').count(),'resolved':db.query(AISelfHealingIncident).filter(AISelfHealingIncident.status=='resolved').count(),'regions':db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).count()}

    @staticmethod
    def create_policy(db, data):
        p=AISelfHealingPolicy(name=str(data.get('name') or 'Global Self-Healing Policy')[:140],error_threshold=max(1,min(50,float(data.get('error_threshold',8)))),latency_threshold_ms=max(100,min(10000,float(data.get('latency_threshold_ms',1500)))),recovery_error_threshold=max(0.1,min(20,float(data.get('recovery_error_threshold',3)))),cooldown_minutes=max(1,min(1440,int(data.get('cooldown_minutes',10)))),require_approval=bool(data.get('require_approval',True)))
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def scan(db, policy_id=None):
        policy=db.get(AISelfHealingPolicy,policy_id) if policy_id else db.query(AISelfHealingPolicy).filter(AISelfHealingPolicy.enabled.is_(True)).order_by(AISelfHealingPolicy.id.desc()).first()
        if not policy or not policy.enabled: raise ValueError('Create or enable a self-healing policy first')
        regions=db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all()
        if not regions: raise ValueError('No enabled regions are configured')
        detected=[]
        for r in regions:
            trigger=''
            if r.health=='critical': trigger='critical_health'
            elif float(r.error_rate)>=policy.error_threshold: trigger='error_rate'
            elif float(r.latency_ms)>=policy.latency_threshold_ms: trigger='latency'
            if not trigger: continue
            existing=db.query(AISelfHealingIncident).filter(AISelfHealingIncident.region_id==r.id,AISelfHealingIncident.status.in_(['detected','awaiting_approval','failed_over'])).first()
            if existing:
                detected.append(existing); continue
            cooldown=db.query(AISelfHealingIncident).filter(AISelfHealingIncident.region_id==r.id,AISelfHealingIncident.detected_at>=datetime.utcnow()-timedelta(minutes=policy.cooldown_minutes)).first()
            if cooldown: continue
            candidates=[x for x in regions if x.id!=r.id and x.health=='healthy' and float(x.capacity)>=20]
            candidates.sort(key=lambda x:(float(x.error_rate)*4+float(x.latency_ms)/100+max(0,40-float(x.capacity))),)
            target=candidates[0] if candidates else None
            before={str(x.id):{'weight':float(x.weight),'health':x.health} for x in regions}
            incident=AISelfHealingIncident(policy_id=policy.id,region_id=r.id,failover_region_id=target.id if target else None,severity='critical' if trigger=='critical_health' else 'high',status='awaiting_approval' if policy.require_approval else 'detected',trigger=trigger,detail=f'{r.name} triggered {trigger}; '+(f'healthy failover candidate: {target.name}' if target else 'No healthy failover region available.'),before_state=before,metrics={'health':r.health,'latency_ms':float(r.latency_ms),'error_rate':float(r.error_rate),'capacity':float(r.capacity)})
            db.add(incident); db.flush(); detected.append(incident)
        db.commit()
        if not policy.require_approval:
            for incident in detected:
                if incident.status == 'detected' and incident.failover_region_id:
                    AISelfHealing.failover(db, incident.id, approve=True)
        return [{'id':x.id,'region_id':x.region_id,'failover_region_id':x.failover_region_id,'status':x.status,'trigger':x.trigger,'detail':x.detail} for x in detected]

    @staticmethod
    def failover(db, incident_id, approve=False):
        inc=db.get(AISelfHealingIncident,incident_id)
        if not inc: raise ValueError('Incident not found')
        if inc.status not in ('detected','awaiting_approval'): raise ValueError('Incident is not eligible for failover')
        policy=db.get(AISelfHealingPolicy,inc.policy_id) if inc.policy_id else None
        if not policy or not policy.enabled: raise ValueError('Policy is disabled')
        if policy.require_approval and not approve:
            inc.status='awaiting_approval'; db.commit(); db.refresh(inc); return inc
        source=db.get(AIGlobalRegion,inc.region_id); target=db.get(AIGlobalRegion,inc.failover_region_id) if inc.failover_region_id else None
        if not source or not target or not target.enabled or target.health!='healthy' or target.capacity<10: raise ValueError('No safe healthy failover target is available')
        moved=max(0,float(source.weight)); target.weight=min(100,float(target.weight)+moved); source.weight=0; source.health='critical'
        inc.after_state={str(source.id):{'weight':float(source.weight),'health':source.health},str(target.id):{'weight':float(target.weight),'health':target.health}}
        inc.status='failed_over'; inc.detail=f'Traffic shifted from {source.name} to {target.name}.'
        db.add(AIGlobalTrafficEvent(region_id=source.id,action='self_healing_failover',from_region_id=source.id,to_region_id=target.id,detail=inc.detail,metrics=inc.metrics))
        db.commit(); db.refresh(inc); return inc

    @staticmethod
    def recover(db, incident_id):
        inc=db.get(AISelfHealingIncident,incident_id)
        if not inc or inc.status!='failed_over': raise ValueError('Only failed-over incidents can be recovered')
        policy=db.get(AISelfHealingPolicy,inc.policy_id); source=db.get(AIGlobalRegion,inc.region_id); target=db.get(AIGlobalRegion,inc.failover_region_id)
        if not policy or not source or not target: raise ValueError('Incident dependencies not found')
        if source.health=='critical' or float(source.error_rate)>policy.recovery_error_threshold or float(source.latency_ms)>policy.latency_threshold_ms: raise ValueError('Region has not met recovery health thresholds')
        previous=inc.before_state.get(str(source.id),{}).get('weight',0)
        target_previous=inc.before_state.get(str(target.id),{}).get('weight',target.weight)
        source.weight=min(100,max(0,float(previous))); target.weight=min(100,max(0,float(target_previous))); source.health='healthy'
        inc.status='resolved'; inc.resolved_at=datetime.utcnow(); inc.after_state={str(source.id):{'weight':float(source.weight),'health':source.health},str(target.id):{'weight':float(target.weight),'health':target.health}}
        inc.detail='Region passed recovery checks; traffic weights restored.'
        db.add(AIGlobalTrafficEvent(region_id=source.id,action='self_healing_recovery',from_region_id=target.id,to_region_id=source.id,detail=inc.detail,metrics=inc.metrics))
        db.commit(); db.refresh(inc); return inc
