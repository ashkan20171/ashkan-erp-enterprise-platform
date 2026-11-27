from collections import Counter, defaultdict
from datetime import datetime
from statistics import mean
from backend.app.models.process_orchestration import ProcessNodeExecution
from backend.app.models.bpm_intelligence import HumanTask
from backend.app.models.process_mining import ProcessMiningSnapshot, DigitalTwinScenario

class ProcessMining:
    @staticmethod
    def analyze(db):
        rows = db.query(ProcessNodeExecution).order_by(ProcessNodeExecution.instance_id, ProcessNodeExecution.started_at).all()
        by_instance = defaultdict(list)
        for r in rows: by_instance[r.instance_id].append(r)
        variants=[]; bottlenecks=[]; anomalies=[]; durations=[]
        node_stats=defaultdict(list)
        for iid, items in by_instance.items():
            path=' > '.join(x.node_id for x in items)
            variants.append(path)
            for x in items:
                if x.completed_at and x.started_at:
                    d=max(0,(x.completed_at-x.started_at).total_seconds()/60); durations.append(d); node_stats[x.node_id].append(d)
                    if d > 120: anomalies.append({'instance_id':iid,'node_id':x.node_id,'type':'slow_node','minutes':round(d,2)})
        for node, vals in node_stats.items():
            avg=mean(vals)
            bottlenecks.append({'node_id':node,'avg_minutes':round(avg,2),'executions':len(vals),'score':round(avg*len(vals),2)})
        bottlenecks.sort(key=lambda x:x['score'], reverse=True)
        variant_counts=Counter(variants)
        variant_list=[{'path':p,'count':c,'share':round(c/max(1,len(variants))*100,1)} for p,c in variant_counts.most_common(10)]
        non_completed=sum(1 for x in rows if x.status not in ('completed','success'))
        conformance=max(0,100-(non_completed/max(1,len(rows))*100))
        snapshot=ProcessMiningSnapshot(conformance_score=conformance,cycle_time_minutes=mean(durations) if durations else 0,variants=variant_list,bottlenecks=bottlenecks[:10],anomalies=anomalies[:25])
        db.add(snapshot); db.commit(); db.refresh(snapshot)
        return {'id':snapshot.id,'instances':len(by_instance),'events':len(rows),'conformance_score':round(conformance,1),'avg_node_minutes':round(mean(durations),2) if durations else 0,'variants':variant_list,'bottlenecks':bottlenecks[:10],'anomalies':anomalies[:25]}

    @staticmethod
    def digital_twin(db, payload):
        base=ProcessMining.analyze(db)
        volume=float(payload.get('volume_factor',1)); resource=float(payload.get('resource_factor',1)); sla=float(payload.get('sla_factor',1))
        cycle=base['avg_node_minutes']*(volume/max(resource,0.1))
        breach=min(100,max(0,(cycle/max(sla,0.1)-cycle)*0.6)) if cycle else 0
        result={'projected_cycle_minutes':round(cycle,2),'projected_sla_risk':round(breach,1),'projected_throughput_factor':round(resource/max(volume,0.1),2),'bottleneck_pressure':round(base['bottlenecks'][0]['score']*volume/max(resource,0.1),2) if base['bottlenecks'] else 0}
        item=DigitalTwinScenario(name=payload.get('name','Scenario'),input_data={'volume_factor':volume,'resource_factor':resource,'sla_factor':sla},result=result)
        db.add(item); db.commit(); db.refresh(item)
        return {'id':item.id,'name':item.name,'result':result}
