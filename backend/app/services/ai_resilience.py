from datetime import datetime
from backend.app.models.ai_global_traffic import AIGlobalRegion
from backend.app.models.ai_resilience import AIResiliencePolicy, AIChaosExperiment, AIResilienceDrill

FAULTS = {'region_unavailable', 'latency_injection', 'error_injection', 'capacity_reduction'}

class AIResilience:
    @staticmethod
    def overview(db):
        experiments = db.query(AIChaosExperiment).all()
        drills = db.query(AIResilienceDrill).all()
        policies = db.query(AIResiliencePolicy).all()
        avg = round(sum(float(x.score) for x in drills) / len(drills), 1) if drills else 0
        return {'policies': len(policies), 'enabled_policies': sum(1 for x in policies if x.enabled),
                'experiments': len(experiments), 'completed_experiments': sum(1 for x in experiments if x.status == 'completed'),
                'pending_approval': sum(1 for x in experiments if x.status == 'awaiting_approval'),
                'drills': len(drills), 'resilience_score': avg,
                'regions': db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True)).count()}

    @staticmethod
    def create_policy(db, data):
        faults = data.get('allowed_faults') or ['region_unavailable', 'latency_injection', 'error_injection', 'capacity_reduction']
        faults = [x for x in faults if x in FAULTS]
        if not faults: raise ValueError('At least one supported fault type is required')
        p = AIResiliencePolicy(name=str(data.get('name') or 'Resilience Policy')[:140],
            environment='simulation', allowed_faults=faults,
            allowed_region_ids=[int(x) for x in (data.get('allowed_region_ids') or [])],
            max_intensity=max(1, min(100, float(data.get('max_intensity', 25)))),
            max_blast_radius=max(1, min(100, float(data.get('max_blast_radius', 10)))),
            require_approval=bool(data.get('require_approval', True)),
            rto_target_seconds=max(1, min(86400, int(data.get('rto_target_seconds', 300)))),
            rpo_target_seconds=max(0, min(86400, int(data.get('rpo_target_seconds', 60)))))
        db.add(p); db.commit(); db.refresh(p); return p

    @staticmethod
    def create_experiment(db, data):
        policy = db.get(AIResiliencePolicy, int(data.get('policy_id') or 0))
        if not policy or not policy.enabled: raise ValueError('An enabled resilience policy is required')
        fault = str(data.get('fault_type') or '')
        if fault not in FAULTS or fault not in (policy.allowed_faults or []): raise ValueError('Fault type is not allowed by policy')
        region_id = int(data.get('target_region_id') or 0)
        region = db.get(AIGlobalRegion, region_id)
        if not region or not region.enabled: raise ValueError('Target region is not enabled')
        if policy.allowed_region_ids and region_id not in policy.allowed_region_ids: raise ValueError('Target region is outside policy scope')
        intensity = max(1, min(100, float(data.get('intensity', 10))))
        blast = max(1, min(100, float(data.get('blast_radius', 5))))
        duration = max(10, min(3600, int(data.get('duration_seconds', 60))))
        if intensity > policy.max_intensity or blast > policy.max_blast_radius: raise ValueError('Experiment exceeds policy safety limits')
        baseline = {'region': region.name, 'health': region.health, 'latency_ms': float(region.latency_ms), 'error_rate': float(region.error_rate), 'capacity': float(region.capacity), 'traffic_weight': float(region.weight)}
        exp = AIChaosExperiment(policy_id=policy.id, name=str(data.get('name') or f'{fault} · {region.name}')[:160], fault_type=fault, target_region_id=region_id, intensity=intensity, duration_seconds=duration, blast_radius=blast, status='awaiting_approval' if policy.require_approval else 'draft', simulation_only=True, baseline=baseline, safety_checks={'policy_enabled': True, 'region_in_scope': True, 'intensity_within_limit': True, 'blast_radius_within_limit': True, 'simulation_only': True})
        db.add(exp); db.commit(); db.refresh(exp); return exp

    @staticmethod
    def simulate(db, experiment_id):
        exp = db.get(AIChaosExperiment, experiment_id)
        if not exp: raise ValueError('Experiment not found')
        if exp.status not in ('draft', 'awaiting_approval', 'simulated'): raise ValueError('Experiment cannot be simulated in its current state')
        region = db.get(AIGlobalRegion, exp.target_region_id)
        if not region: raise ValueError('Target region not found')
        base = exp.baseline or {}
        intensity = float(exp.intensity)
        if exp.fault_type == 'region_unavailable':
            impact = {'health_during_test': 'critical', 'estimated_latency_ms': max(10000, float(base.get('latency_ms', 0)) * 5), 'estimated_error_rate': min(100, max(50, float(base.get('error_rate', 0)) + intensity)), 'estimated_capacity': 0}
        elif exp.fault_type == 'latency_injection':
            impact = {'health_during_test': base.get('health', 'healthy'), 'estimated_latency_ms': float(base.get('latency_ms', 0)) + intensity * 20, 'estimated_error_rate': float(base.get('error_rate', 0)), 'estimated_capacity': float(base.get('capacity', 0))}
        elif exp.fault_type == 'error_injection':
            impact = {'health_during_test': base.get('health', 'healthy'), 'estimated_latency_ms': float(base.get('latency_ms', 0)), 'estimated_error_rate': min(100, float(base.get('error_rate', 0)) + intensity), 'estimated_capacity': float(base.get('capacity', 0))}
        else:
            impact = {'health_during_test': base.get('health', 'healthy'), 'estimated_latency_ms': float(base.get('latency_ms', 0)) * (1 + intensity / 100), 'estimated_error_rate': float(base.get('error_rate', 0)), 'estimated_capacity': max(0, float(base.get('capacity', 0)) - intensity)}
        safe_regions = db.query(AIGlobalRegion).filter(AIGlobalRegion.enabled.is_(True), AIGlobalRegion.id != region.id, AIGlobalRegion.health == 'healthy', AIGlobalRegion.capacity >= 20).all()
        failover_available = bool(safe_regions)
        estimated_rto = 45 + exp.duration_seconds * 0.25 if failover_available else 900 + exp.duration_seconds
        estimated_rpo = 5 if failover_available else 180
        policy = db.get(AIResiliencePolicy, exp.policy_id) if exp.policy_id else None
        findings = []
        if not failover_available: findings.append('No healthy failover region has sufficient spare capacity.')
        if policy and estimated_rto > policy.rto_target_seconds: findings.append('Estimated RTO exceeds the policy target.')
        if policy and estimated_rpo > policy.rpo_target_seconds: findings.append('Estimated RPO exceeds the policy target.')
        readiness = max(0, min(100, 100 - (35 if not failover_available else 0) - (20 if policy and estimated_rto > policy.rto_target_seconds else 0) - (15 if policy and estimated_rpo > policy.rpo_target_seconds else 0) - exp.blast_radius * .3))
        exp.results = {'impact': impact, 'failover_available': failover_available, 'estimated_rto_seconds': round(estimated_rto, 1), 'estimated_rpo_seconds': round(estimated_rpo, 1), 'readiness_score': round(readiness, 1), 'findings': findings, 'recommendation': 'Run a controlled recovery drill' if findings else 'System appears ready for a supervised drill'}
        exp.status = 'simulated'; db.commit(); db.refresh(exp); return exp

    @staticmethod
    def approve_and_run(db, experiment_id, approved=False):
        exp = db.get(AIChaosExperiment, experiment_id)
        if not exp: raise ValueError('Experiment not found')
        policy = db.get(AIResiliencePolicy, exp.policy_id) if exp.policy_id else None
        if not policy or not policy.enabled: raise ValueError('Policy is missing or disabled')
        if policy.require_approval and not approved: raise ValueError('Explicit administrator approval is required')
        if exp.status not in ('simulated', 'awaiting_approval', 'draft'): raise ValueError('Experiment is not ready for a drill')
        if not exp.results: AIResilience.simulate(db, experiment_id); db.refresh(exp)
        # Safe drill: records a simulated exercise only; no real infrastructure fault is injected.
        exp.status = 'completed'; exp.started_at = datetime.utcnow(); exp.completed_at = datetime.utcnow()
        exp.results = {**(exp.results or {}), 'execution_mode': 'simulation_only', 'infrastructure_mutated': False, 'approved_by_admin': bool(approved)}
        result = exp.results
        drill = AIResilienceDrill(name=exp.name, drill_type=exp.fault_type, status='completed', rto_seconds=float(result.get('estimated_rto_seconds', 0)), rpo_seconds=float(result.get('estimated_rpo_seconds', 0)), target_rto_seconds=policy.rto_target_seconds, target_rpo_seconds=policy.rpo_target_seconds, score=float(result.get('readiness_score', 0)), findings=result.get('findings', []))
        db.add(drill); db.commit(); db.refresh(exp); return exp

    @staticmethod
    def abort(db, experiment_id):
        exp = db.get(AIChaosExperiment, experiment_id)
        if not exp: raise ValueError('Experiment not found')
        if exp.status == 'completed': raise ValueError('Completed experiment cannot be aborted')
        exp.status = 'aborted'; exp.completed_at = datetime.utcnow(); db.commit(); db.refresh(exp); return exp
