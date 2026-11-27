from backend.app.models.ai_global_traffic import AIGlobalRegion
from backend.app.models.ai_edge_optimization import AIEdgeOptimizationPolicy, AIEdgeTrafficForecast, AIEdgeOptimizationDecision

class AIEdgeOptimization:
    @staticmethod
    def overview(db):
        regions = db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all()
        forecasts = db.query(AIEdgeTrafficForecast).order_by(AIEdgeTrafficForecast.id.desc()).limit(100).all()
        return {
            'regions': len(regions),
            'healthy_regions': sum(1 for r in regions if r.health == 'healthy'),
            'active_policies': db.query(AIEdgeOptimizationPolicy).filter(AIEdgeOptimizationPolicy.active.is_(True)).count(),
            'forecasts': db.query(AIEdgeTrafficForecast).count(),
            'decisions': db.query(AIEdgeOptimizationDecision).count(),
            'high_risk_forecasts': sum(1 for f in forecasts if f.risk == 'high'),
            'last_decision': AIEdgeOptimizationDecision.id if db.query(AIEdgeOptimizationDecision).count() else None,
        }

    @staticmethod
    def create_policy(db, payload):
        p = AIEdgeOptimizationPolicy(
            name=str(payload.get('name','Predictive Edge Optimization')).strip(),
            objective=payload.get('objective','balanced'),
            latency_weight=float(payload.get('latency_weight',40)),
            capacity_weight=float(payload.get('capacity_weight',30)),
            error_weight=float(payload.get('error_weight',20)),
            cost_weight=float(payload.get('cost_weight',10)),
            prediction_window_minutes=max(5,min(int(payload.get('prediction_window_minutes',30)),360)),
            auto_apply=bool(payload.get('auto_apply',False)),
            active=True,
        )
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def forecast(db, horizon=30):
        horizon=max(5,min(int(horizon),360)); rows=[]
        for r in db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).all():
            current=max(0,100-float(r.capacity))
            pressure=(float(r.latency_ms)/20)+(float(r.error_rate)*4)
            predicted=max(0,current*(1+min(1.5,pressure/200)*horizon/60))
            confidence=max(50,min(98,92-pressure/5))
            risk='high' if predicted>=90 else 'medium' if predicted>=70 else 'low'
            f=AIEdgeTrafficForecast(region_id=r.id,current_traffic=current,predicted_traffic=predicted,confidence=confidence,horizon_minutes=horizon,risk=risk,factors={'latency_ms':r.latency_ms,'error_rate':r.error_rate,'capacity':r.capacity})
            db.add(f); rows.append(f)
        db.commit(); return rows

    @staticmethod
    def optimize(db, policy_id=None, apply=False):
        policy=db.get(AIEdgeOptimizationPolicy,policy_id) if policy_id else db.query(AIEdgeOptimizationPolicy).filter(AIEdgeOptimizationPolicy.active.is_(True)).order_by(AIEdgeOptimizationPolicy.id.desc()).first()
        if not policy: policy=AIEdgeOptimizationPolicy(name='Default Predictive Optimization')
        regions=db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True),AIGlobalRegion.health!='critical').all()
        if not regions: raise ValueError('No healthy region available')
        scored=[]
        for r in regions:
            latency=max(0,100-min(float(r.latency_ms),2000)/20)
            capacity=max(0,min(float(r.capacity),100))
            errors=max(0,100-min(float(r.error_rate)*10,100))
            score=(latency*policy.latency_weight+capacity*policy.capacity_weight+errors*policy.error_weight)/max(1,policy.latency_weight+policy.capacity_weight+policy.error_weight+policy.cost_weight)
            scored.append((score,r))
        scored.sort(key=lambda x:x[0],reverse=True); best_score,best=scored[0]
        forecasts=AIEdgeTrafficForecast
        current=db.query(AIGlobalRegion).order_by(AIGlobalRegion.capacity.asc()).first()
        action='rebalance' if current and current.id != best.id and current.capacity < 30 else 'hold'
        applied=bool(apply and policy.auto_apply and action!='hold')
        if applied:
            best.weight=min(100,max(best.weight,60)); current.weight=max(0,min(current.weight,20))
        d=AIEdgeOptimizationDecision(policy_id=policy.id if policy.id else None,action=action,from_region_id=current.id if current else None,to_region_id=best.id,score=best_score,reason='Predictive score favors healthier latency/capacity/error profile',applied=applied,metrics={'candidates':[{'region':r.name,'score':round(s,2),'latency_ms':r.latency_ms,'capacity':r.capacity,'error_rate':r.error_rate} for s,r in scored]})
        db.add(d); db.commit(); db.refresh(d)
        return {'action':action,'applied':applied,'target_region':best.name,'score':round(best_score,2),'candidates':d.metrics['candidates']}
