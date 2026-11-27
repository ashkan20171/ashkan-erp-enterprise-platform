from __future__ import annotations
from datetime import datetime, timedelta
from typing import Any
import re
from sqlalchemy.orm import Session
from backend.app.models.process_orchestration import ProcessDefinition, ProcessInstance, ProcessApproval, ProcessNodeExecution, ProcessSubprocessRun

class BPMRuntime:
    @staticmethod
    def graph(process): return process.graph or {'nodes': [], 'edges': []}
    @staticmethod
    def node(graph, node_id): return next((n for n in graph.get('nodes', []) if str(n.get('id')) == str(node_id)), None)
    @staticmethod
    def outgoing(graph, node_id): return [e for e in graph.get('edges', []) if str(e.get('source')) == str(node_id)]
    @staticmethod
    def incoming(graph, node_id): return [e for e in graph.get('edges', []) if str(e.get('target')) == str(node_id)]
    @staticmethod
    def condition(expression, context):
        if not expression: return True
        expr=str(expression).strip()
        m=re.match(r'^([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)\s*(==|!=|>=|<=|>|<)\s*(.+)$',expr)
        if not m: return bool(context.get(expr,False))
        key,op,raw=m.groups(); value=context
        for part in key.split('.'): value=value.get(part) if isinstance(value,dict) else None
        raw=raw.strip().strip('"\'')
        try: target=float(raw) if '.' in raw else int(raw)
        except ValueError: target=raw
        try: return {'==':value==target,'!=':value!=target,'>':value>target,'<':value<target,'>=':value>=target,'<=':value<=target}[op]
        except TypeError: return False

    @classmethod
    def record(cls, db, instance, node, status='completed', branch=None, detail=None, attempt=1):
        now=datetime.utcnow(); db.add(ProcessNodeExecution(instance_id=instance.id,node_id=str(node.get('id')),node_type=str(node.get('type')),branch_key=branch,status=status,attempt=attempt,detail=detail,started_at=now,completed_at=now if status=='completed' else None))

    @classmethod
    def _finish_branch(cls, db, instance, branch_key):
        ctx=dict(instance.context or {}); rt=dict(ctx.get('_runtime') or {}); par=rt.get('parallel')
        if not par: return False
        done=set(par.get('completed',[])); done.add(branch_key); par['completed']=list(done); rt['parallel']=par; ctx['_runtime']=rt; instance.context=ctx
        return set(par.get('pending',[])).issubset(done)

    @classmethod
    def enter(cls, db: Session, instance: ProcessInstance, node_id: str, context=None, branch_key=None):
        process=db.query(ProcessDefinition).filter(ProcessDefinition.id==instance.process_id).first()
        if not process: instance.status='failed'; return
        graph=cls.graph(process); node=cls.node(graph,node_id)
        if not node: instance.status='failed'; return
        ctx=dict(context if context is not None else instance.context or {}); rt=dict(ctx.get('_runtime') or {}); rt['node_id']=node_id
        if branch_key: rt['branch']=branch_key
        ctx['_runtime']=rt; instance.context=ctx
        ntype=node.get('type'); cfg=node.get('config') or {}
        if ntype=='parallel_gateway' and cfg.get('mode','split')=='join':
            incoming=cls.incoming(graph,node_id); key=branch_key or rt.get('branch') or node_id
            ready=cls._finish_branch(db,instance,key)
            if not ready: instance.status='waiting_parallel'; cls.record(db,instance,node,'waiting',key,{'waiting_for':len(incoming)}); return
            cls.record(db,instance,node,'completed',key,{'joined':True}); instance.status='running'
            outs=cls.outgoing(graph,node_id)
            if outs: return cls.enter(db,instance,str(outs[0]['target']),ctx)
            instance.status='completed'; instance.completed_at=datetime.utcnow(); return
        if ntype=='start':
            cls.record(db,instance,node,'completed',branch_key)
            outs=cls.outgoing(graph,node_id)
            return cls.enter(db,instance,str(outs[0]['target']),ctx,branch_key) if outs else cls._complete(instance)
        if ntype=='end': cls.record(db,instance,node,'completed',branch_key); return cls._complete(instance)
        if ntype=='condition':
            result=cls.condition(cfg.get('expression'),ctx); labels={'true','yes','بله'} if result else {'false','no','خیر'}
            outs=[e for e in cls.outgoing(graph,node_id) if str(e.get('label','')).lower() in labels] or cls.outgoing(graph,node_id)[:1]
            cls.record(db,instance,node,'completed',branch_key,{'result':result})
            return cls.enter(db,instance,str(outs[0]['target']),ctx,branch_key) if outs else cls._complete(instance)
        if ntype=='parallel_gateway':
            outs=cls.outgoing(graph,node_id)
            if len(outs)<=1: return cls.enter(db,instance,str(outs[0]['target']),ctx,branch_key) if outs else cls._complete(instance)
            par={'gateway':node_id,'pending':[str(e['target']) for e in outs],'completed':[],'join':cfg.get('join_node')}
            rt['parallel']=par; ctx['_runtime']=rt; instance.context=ctx; instance.status='running'; cls.record(db,instance,node,'completed',branch_key,{'branches':par['pending']})
            for e in outs: cls.enter(db,instance,str(e['target']),ctx,str(e['target']))
            if instance.status=='running' and not par['completed']: instance.status='waiting_parallel'
            return
        if ntype=='approval':
            instance.status='waiting_approval'; timeout=int(cfg.get('timeout_minutes',process.sla_minutes or 1440) or 1440); instance.due_at=datetime.utcnow()+timedelta(minutes=timeout)
            db.add(ProcessApproval(instance_id=instance.id,stage_id=None,node_id=node_id,status='pending')); cls.record(db,instance,node,'waiting',branch_key,{'role':cfg.get('role','manager')}); return
        if ntype=='timer':
            instance.status='waiting_timer'; instance.due_at=datetime.utcnow()+timedelta(minutes=int(cfg.get('minutes',5) or 5)); cls.record(db,instance,node,'waiting',branch_key,{'minutes':cfg.get('minutes',5)}); return
        if ntype=='subprocess':
            child_id=cfg.get('process_id'); child=db.query(ProcessDefinition).filter(ProcessDefinition.id==child_id).first()
            if not child: instance.status='failed'; cls.record(db,instance,node,'failed',branch_key,{'error':'Sub-process definition not found'}); return
            child=ProcessInstance(process_id=child.id,event_id=f'parent:{instance.id}',event_type='subprocess.started',status='running',current_stage=1,started_at=datetime.utcnow(),context=dict(ctx)); db.add(child); db.flush(); db.add(ProcessSubprocessRun(parent_instance_id=instance.id,child_instance_id=child.id,node_id=node_id)); instance.status='waiting_subprocess'; cls.record(db,instance,node,'waiting',branch_key,{'child_instance_id':child.id})
            starts=[n for n in cls.graph(child).get('nodes',[]) if n.get('type')=='start']
            if starts: cls.enter(db,child,str(starts[0]['id']),dict(child.context or {}))
            return
        if ntype in ('notification','action'):
            attempts=int(rt.get('attempts',{}).get(node_id,0))+1; attempts_map=dict(rt.get('attempts',{})); attempts_map[node_id]=attempts; rt['attempts']=attempts_map; ctx['_runtime']=rt; instance.context=ctx
            if cfg.get('simulate_failure') and attempts < int(cfg.get('retry_max',process.max_retry_attempts or 3)):
                cls.record(db,instance,node,'retrying',branch_key,{'attempt':attempts}); instance.status='waiting_retry'; instance.due_at=datetime.utcnow()+timedelta(seconds=int(cfg.get('retry_delay_seconds',10) or 10)); return
            if cfg.get('simulate_failure'):
                cls.record(db,instance,node,'failed',branch_key,{'attempt':attempts}); return cls.compensate(db,instance,node_id,ctx)
            cls.record(db,instance,node,'completed',branch_key,{'attempt':attempts}); outs=cls.outgoing(graph,node_id)
            return cls.enter(db,instance,str(outs[0]['target']),ctx,branch_key) if outs else cls._complete(instance)
        cls.record(db,instance,node,'completed',branch_key); outs=cls.outgoing(graph,node_id); return cls.enter(db,instance,str(outs[0]['target']),ctx,branch_key) if outs else cls._complete(instance)

    @staticmethod
    def _complete(instance): instance.status='completed'; instance.completed_at=datetime.utcnow()

    @classmethod
    def continue_timer(cls,db,instance):
        if instance.status not in ('waiting_timer','waiting_retry') or (instance.due_at and instance.due_at>datetime.utcnow()): return instance
        process=db.query(ProcessDefinition).filter(ProcessDefinition.id==instance.process_id).first(); rt=(instance.context or {}).get('_runtime',{}); node_id=rt.get('node_id'); branch=rt.get('branch'); instance.status='running'; outs=cls.outgoing(cls.graph(process),node_id)
        if outs: cls.enter(db,instance,str(outs[0]['target']),dict(instance.context or {}),branch)
        return instance

    @classmethod
    def compensate(cls,db,instance,node_id,ctx):
        process=db.query(ProcessDefinition).filter(ProcessDefinition.id==instance.process_id).first(); node=cls.node(cls.graph(process),node_id); comp=(node.get('config') or {}).get('compensation_node') if node else None
        if comp: instance.status='compensating'; return cls.enter(db,instance,str(comp),ctx,(ctx.get('_runtime') or {}).get('branch'))
        instance.status='failed'; instance.completed_at=datetime.utcnow(); return instance
