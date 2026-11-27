import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

type NodeType = 'start'|'approval'|'condition'|'parallel_gateway'|'notification'|'timer'|'action'|'end';
interface FlowNode { id:string; type:NodeType; label:string; x:number; y:number; config:Record<string, any>; }
interface FlowEdge { id:string; source:string; target:string; label?:string; }
interface FlowGraph { nodes:FlowNode[]; edges:FlowEdge[]; viewport:{x:number;y:number;zoom:number}; }

@Component({selector:'app-process-orchestration',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./process-orchestration.component.html',styleUrls:['./process-orchestration.component.scss']})
export class ProcessOrchestrationComponent {
  private api=inject(BackendApiService);
  data:any={}; intelligence:any={}; analytics:any={}; tasks:any[]=[]; slas:any[]=[]; escalations:any[]=[]; delegations:any[]=[]; approvalPolicies:any[]=[]; processes:any[]=[]; instances:any[]=[]; approvals:any[]=[]; message=''; loading=false;
  selectedProcessId:number|null=null; selectedNodeId:string|null=null; connectFrom:string|null=null; designerMode='select'; validation:any=null;
  form:any={name:'فرآیند تأیید سفارش',event_pattern:'sales.order.created',execution_mode:'sequential',sla_minutes:1440,enabled:true,stages:[{name:'بررسی مدیر',approver_role:'manager',timeout_minutes:1440,escalation_role:'admin'},{name:'تأیید مالی',approver_role:'finance',timeout_minutes:720,escalation_role:'admin'}]};
  graph:FlowGraph={nodes:[
    {id:'start-1',type:'start',label:'شروع',x:55,y:170,config:{}},
    {id:'approval-1',type:'approval',label:'تأیید مدیر',x:270,y:120,config:{role:'manager',timeout_minutes:1440}},
    {id:'condition-1',type:'condition',label:'بررسی مبلغ',x:500,y:120,config:{expression:'amount > 100000000'}},
    {id:'approval-2',type:'approval',label:'تأیید مالی',x:735,y:70,config:{role:'finance',timeout_minutes:720}},
    {id:'notification-1',type:'notification',label:'اعلان نتیجه',x:735,y:205,config:{channel:'in-app'}},
    {id:'end-1',type:'end',label:'پایان',x:980,y:145,config:{}}
  ],edges:[
    {id:'e1',source:'start-1',target:'approval-1'},
    {id:'e2',source:'approval-1',target:'condition-1'},
    {id:'e3',source:'condition-1',target:'approval-2',label:'بله'},
    {id:'e4',source:'condition-1',target:'notification-1',label:'خیر'},
    {id:'e5',source:'approval-2',target:'end-1'},
    {id:'e6',source:'notification-1',target:'end-1'}
  ],viewport:{x:0,y:0,zoom:1}};
  palette:{type:NodeType;label:string;icon:string}[]=[
    {type:'start',label:'شروع',icon:'▶'},{type:'approval',label:'تأیید',icon:'✓'},{type:'condition',label:'شرط',icon:'◇'},
    {type:'parallel_gateway',label:'Parallel',icon:'+'},{type:'notification',label:'اعلان',icon:'✉'},{type:'timer',label:'Timer',icon:'◷'},
    {type:'action',label:'Action',icon:'⚙'},{type:'end',label:'پایان',icon:'■'}
  ];


  claimTask(id:number){this.api.post<any>(`/bpm-intelligence/tasks/${id}/claim`,{}).subscribe({next:()=>{this.message='وظیفه به شما واگذار شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'دریافت وظیفه ناموفق بود'});}
  delegateTask(id:number){const to=window.prompt('نام کاربری جانشین را وارد کنید'); if(!to)return; this.api.post<any>(`/bpm-intelligence/tasks/${id}/delegate`,{to_user:to,reason:'Delegated from task inbox'}).subscribe({next:()=>{this.message='وظیفه واگذار شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'واگذاری ناموفق بود'});}
  saveApprovalPolicy(nodeId:string){const mode=window.prompt('Approval mode: single / all / majority','single')||'single'; this.api.post<any>('/bpm-intelligence/approval-policies',{node_id:nodeId,mode,required_count:1,delegation_allowed:true}).subscribe({next:()=>{this.message='سیاست تأیید ذخیره شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'ذخیره سیاست ناموفق بود'});}

  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.api.get<any>('/process-orchestration/intelligence/overview').subscribe({next:v=>this.intelligence=v,error:()=>{}}); this.api.get<any>('/bpm-intelligence/analytics').subscribe({next:v=>this.analytics=v,error:()=>{}}); this.api.get<any[]>('/bpm-intelligence/delegations').subscribe({next:v=>this.delegations=v,error:()=>this.delegations=[]}); this.api.get<any[]>('/bpm-intelligence/approval-policies').subscribe({next:v=>this.approvalPolicies=v,error:()=>this.approvalPolicies=[]}); this.api.get<any[]>('/process-orchestration/tasks').subscribe({next:v=>this.tasks=v,error:()=>this.tasks=[]}); this.api.get<any[]>('/process-orchestration/sla').subscribe({next:v=>this.slas=v,error:()=>this.slas=[]}); this.api.get<any[]>('/process-orchestration/escalations').subscribe({next:v=>this.escalations=v,error:()=>this.escalations=[]}); this.api.get<any>('/process-orchestration/overview').subscribe({next:v=>this.data=v,error:()=>{}}); this.api.get<any[]>('/process-orchestration/processes').subscribe({next:v=>{this.processes=v;this.loading=false},error:(e:any)=>{this.message=e?.error?.detail||'خطا در دریافت فرآیندها';this.loading=false}}); this.api.get<any[]>('/process-orchestration/instances').subscribe({next:v=>this.instances=v,error:()=>this.instances=[]}); this.api.get<any[]>('/process-orchestration/approvals').subscribe({next:v=>this.approvals=v,error:()=>this.approvals=[]});}
  create(){this.form.graph=this.graph; this.api.post<any>('/process-orchestration/processes',this.form).subscribe({next:r=>{this.message='فرآیند ایجاد شد';this.selectedProcessId=r.id;this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'ایجاد فرآیند ناموفق بود'});}
  selectProcess(p:any){this.selectedProcessId=p.id;this.form.name=p.name;this.form.event_pattern=p.event_pattern;this.form.execution_mode=p.execution_mode;this.form.sla_minutes=p.sla_minutes;this.form.enabled=p.enabled;this.graph=JSON.parse(JSON.stringify(p.graph||this.graph));this.validation=null;this.selectedNodeId=null;}
  saveGraph(){if(!this.selectedProcessId){this.message='ابتدا یک فرآیند را انتخاب کنید';return;} this.api.put<any>(`/process-orchestration/processes/${this.selectedProcessId}/graph`,{graph:this.graph}).subscribe({next:r=>{this.validation=r.validation;this.message='طراحی فرآیند ذخیره شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'ذخیره طراحی ناموفق بود'});}
  validate(){this.api.post<any>('/process-orchestration/designer/validate',{graph:this.graph}).subscribe({next:r=>{this.validation=r;this.message=r.valid?'Workflow معتبر است':'Workflow دارای خطا است'},error:(e:any)=>this.message=e?.error?.detail||'اعتبارسنجی ناموفق بود'});}
  addNode(type:NodeType){const count=this.graph.nodes.filter(n=>n.type===type).length+1; const item=this.palette.find(x=>x.type===type); const node:FlowNode={id:`${type}-${Date.now()}-${count}`,type,label:item?.label||type,x:120+(this.graph.nodes.length%4)*210,y:70+(Math.floor(this.graph.nodes.length/4)%4)*120,config:{}}; this.graph.nodes.push(node);this.selectedNodeId=node.id;this.designerMode='select';}
  nodeClick(node:FlowNode,event:MouseEvent){event.stopPropagation(); if(this.designerMode==='connect'){if(!this.connectFrom){this.connectFrom=node.id;this.message='حالا Node مقصد را انتخاب کنید';}else if(this.connectFrom!==node.id){this.graph.edges.push({id:`edge-${Date.now()}`,source:this.connectFrom,target:node.id});this.connectFrom=null;this.message='ارتباط ایجاد شد';}}else this.selectedNodeId=node.id;}
  removeSelected(){if(!this.selectedNodeId)return;const id=this.selectedNodeId;this.graph.nodes=this.graph.nodes.filter(n=>n.id!==id);this.graph.edges=this.graph.edges.filter(e=>e.source!==id&&e.target!==id);this.selectedNodeId=null;}
  removeEdge(id:string){this.graph.edges=this.graph.edges.filter(e=>e.id!==id);}
  moveNode(node:FlowNode,event:DragEvent){const host=(event.currentTarget as HTMLElement).parentElement?.getBoundingClientRect(); if(!host)return; node.x=Math.max(10,event.clientX-host.left-70);node.y=Math.max(10,event.clientY-host.top-35);}
  nodeById(id:string){return this.graph.nodes.find(n=>n.id===id);}
  lineX(n:FlowNode|undefined){return (n?.x||0)+72;}
  lineY(n:FlowNode|undefined){return (n?.y||0)+35;}
  decide(id:number,decision:'approved'|'rejected'){this.api.post<any>(`/process-orchestration/approvals/${id}/decide`,{decision}).subscribe({next:()=>{this.message=decision==='approved'?'تأیید شد':'رد شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'عملیات ناموفق بود'});}
  escalate(){this.api.post<any>('/process-orchestration/escalate',{}).subscribe({next:r=>{this.message=`${r.escalated||0} مورد Escalate شد`;this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'Escalation ناموفق بود'});}
  advanceInstance(id:number){this.api.post<any>(`/process-orchestration/runtime/${id}/advance`,{}).subscribe({next:()=>{this.message='Timer ادامه یافت';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'ادامه Timer ناموفق بود'});}
  completeTask(id:number,data:any={}){this.api.post<any>(`/process-orchestration/tasks/${id}/complete`,{form_data:data}).subscribe({next:()=>{this.message='وظیفه تکمیل شد';this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'تکمیل وظیفه ناموفق بود'});}
  scanSla(){this.api.post<any>('/process-orchestration/sla/scan',{}).subscribe({next:r=>{this.message=`SLA: ${r.breached||0} مورد نقض شد`;this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'اسکن SLA ناموفق بود'});}
  advanceTimers(){this.api.post<any>('/process-orchestration/runtime/advance-timers',{}).subscribe({next:r=>{this.message=`${r.advanced||0} Timer اجرا شد`;this.refresh()},error:(e:any)=>this.message=e?.error?.detail||'اجرای Timerها ناموفق بود'});}
  addStage(){this.form.stages.push({name:`مرحله ${this.form.stages.length+1}`,approver_role:'manager',timeout_minutes:1440,escalation_role:'admin'});}
  get selectedNode(){return this.graph.nodes.find(n=>n.id===this.selectedNodeId);}
}
