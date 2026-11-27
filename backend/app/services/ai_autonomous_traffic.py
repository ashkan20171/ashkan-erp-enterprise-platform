from datetime import datetime, timedelta
from backend.app.models.ai_global_traffic import AIGlobalRegion
from backend.app.models.ai_edge_optimization import AIEdgeTrafficForecast
from backend.app.models.ai_autonomous_traffic import AIAutonomousTrafficPolicy, AIAutonomousTrafficAction

class AIAutonomousTraffic:
    @staticmethod
    def overview(db):
        return {'policies': db.query(AIAutonomousTrafficPolicy).count(), 'enabled_policies': db.query(AIAutonomousTrafficPolicy).filter(AIAutonomousTrafficPolicy.enabled.is_(True)).count(), 'actions': db.query(AIAutonomousTrafficAction).count(), 'awaiting_approval': db.query(AIAutonomousTrafficAction).filter(AIAutonomousTrafficAction.status=='awaiting_approval').count(), 'applied': db.query(AIAutonomousTrafficAction).filter(AIAutonomousTrafficAction.status=='applied').count(), 'rolled_back': db.query(AIAutonomousTrafficAction).filter(AIAutonomousTrafficAction.status=='rolled_back').count()}

    @staticmethod
    def create_policy(db, data):
        mode = data.get('autonomy_mode', 'approval')
        if mode not in ('approval', 'guarded_auto'): raise ValueError('Invalid autonomy mode')
        risk = data.get('max_risk', 'medium')
        if risk not in ('low', 'medium'): raise ValueError('Maximum risk must be low or medium')
        p = AIAutonomousTrafficPolicy(name=str(data.get('name') or 'Global Traffic Guardrails')[:140], autonomy_mode=mode, min_confidence=max(50,min(99,float(data.get('min_confidence',85)))), max_risk=risk, cooldown_minutes=max(5,min(1440,int(data.get('cooldown_minutes',15)))), max_weight_change=max(1,min(30,float(data.get('max_weight_change',20)))), rollback_error_threshold=max(1,min(50,float(data.get('rollback_error_threshold',8)))))
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def simulate(db, policy_id=None):
        policy = db.get(AIAutonomousTrafficPolicy, policy_id) if policy_id else db.query(AIAutonomousTrafficPolicy).filter(AIAutonomousTrafficPolicy.enabled.is_(True)).order_by(AIAutonomousTrafficPolicy.id.desc()).first()
        if not policy: raise ValueError('Create an enabled policy first')
        regions = db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all()
        if len(regions) < 2: raise ValueError('At least two enabled regions are required')
        scored=[]
        for r in regions:
            score=max(0, min(100, 100 - min(float(r.latency_ms),2000)/25 - min(float(r.error_rate)*4,40) + float(r.capacity)*0.18 + (12 if r.health=='healthy' else -25 if r.health=='critical' else 0)))
            scored.append((score,r))
        scored.sort(key=lambda x:x[0], reverse=True)
        target_score,target=scored[0]; source_score,source=min(scored,key=lambda x: float(x[1].weight))
        risk='high' if target.health=='critical' or source.health=='critical' else 'medium' if target_score<65 or source.capacity<25 else 'low'
        forecasts=db.query(AIEdgeTrafficForecast).order_by(AIEdgeTrafficForecast.id.desc()).limit(100).all()
        confidence=max(55,min(98,round(target_score*0.65 + (100-risk_score(risk))*0.35,1)))
        if source.id==target.id or source.capacity>=75: action='hold'
        else: action='rebalance'
        reason=f'Best candidate {target.name} scored {target_score:.1f}; source {source.name} scored {source_score:.1f}. Forecast samples: {len(forecasts)}.'
        before={str(r.id):{'weight':float(r.weight),'capacity':float(r.capacity),'health':r.health,'error_rate':float(r.error_rate)} for r in regions}
        row=AIAutonomousTrafficAction(policy_id=policy.id,action=action,status='simulated',from_region_id=source.id,to_region_id=target.id,confidence=confidence,risk=risk,reason=reason,before_state=before,metrics={'candidate_scores':[{'region_id':r.id,'name':r.name,'score':round(s,1)} for s,r in scored],'forecast_samples':len(forecasts)})
        db.add(row); db.commit(); db.refresh(row)
        eligible=policy.enabled and confidence>=policy.min_confidence and risk in (('low',) if policy.max_risk=='low' else ('low','medium')) and action!='hold'
        return {'action_id':row.id,'action':action,'risk':risk,'confidence':confidence,'eligible':eligible,'mode':policy.autonomy_mode,'source_region':source.name,'target_region':target.name,'reason':reason,'candidate_scores':row.metrics['candidate_scores']}

    @staticmethod
    def execute(db, action_id, approve=False):
        row=db.get(AIAutonomousTrafficAction,action_id)
        if not row: raise ValueError('Action not found')
        if row.status not in ('simulated','awaiting_approval'): raise ValueError('Action is no longer executable')
        policy=db.get(AIAutonomousTrafficPolicy,row.policy_id) if row.policy_id else None
        if not policy or not policy.enabled: raise ValueError('Policy is disabled')
        if row.action=='hold': row.status='rejected'; db.commit(); return row
        if row.confidence < policy.min_confidence or row.risk not in (('low',) if policy.max_risk=='low' else ('low','medium')): raise ValueError('Guardrails rejected this action')
        recent=db.query(AIAutonomousTrafficAction).filter(AIAutonomousTrafficAction.status=='applied',AIAutonomousTrafficAction.created_at>=datetime.utcnow()-timedelta(minutes=policy.cooldown_minutes)).count()
        if recent: raise ValueError('Cooldown active; wait before another traffic change')
        if policy.autonomy_mode=='approval' and not approve:
            row.status='awaiting_approval'; db.commit(); db.refresh(row); return row
        source=db.get(AIGlobalRegion,row.from_region_id); target=db.get(AIGlobalRegion,row.to_region_id)
        if not source or not target: raise ValueError('Region no longer exists')
        delta=min(policy.max_weight_change,max(1,(100-float(target.weight))/2))
        source.weight=max(0,float(source.weight)-delta); target.weight=min(100,float(target.weight)+delta)
        row.after_state={str(source.id):{'weight':source.weight},str(target.id):{'weight':target.weight}}
        row.status='applied'; row.completed_at=datetime.utcnow(); db.commit(); db.refresh(row); return row

    @staticmethod
    def monitor_and_rollback(db, action_id):
        row=db.get(AIAutonomousTrafficAction,action_id)
        if not row or row.status!='applied': raise ValueError('Only applied actions can be monitored')
        policy=db.get(AIAutonomousTrafficPolicy,row.policy_id) if row.policy_id else None
        target=db.get(AIGlobalRegion,row.to_region_id)
        if not policy or not target: raise ValueError('Policy or target region not found')
        observed=float(target.error_rate)
        if observed < policy.rollback_error_threshold:
            return {'rolled_back':False,'observed_error_rate':observed,'threshold':policy.rollback_error_threshold,'status':row.status}
        AIAutonomousTraffic.rollback(db,action_id)
        return {'rolled_back':True,'observed_error_rate':observed,'threshold':policy.rollback_error_threshold,'status':'rolled_back'}

    @staticmethod
    def rollback(db, action_id):
        row=db.get(AIAutonomousTrafficAction,action_id)
        if not row or row.status!='applied': raise ValueError('Only applied actions can be rolled back')
        for key,state in row.before_state.items():
            region=db.get(AIGlobalRegion,int(key))
            if region: region.weight=float(state.get('weight',region.weight))
        row.status='rolled_back'; row.completed_at=datetime.utcnow(); db.commit(); db.refresh(row); return row

def risk_score(risk): return {'low':0,'medium':35,'high':75}.get(risk,50)
