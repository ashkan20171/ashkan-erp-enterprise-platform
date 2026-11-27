import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-lifecycle',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-lifecycle.component.html',styleUrls:['./ai-lifecycle.component.scss']})
export class AiLifecycleComponent {
  overview:any={}; lifecycle:any[]=[]; drift:any[]=[]; incidents:any[]=[]; message='';
  lifecycleForm:any={model_id:null,version:'1.0.0',owner:'AI Governance',status:'draft',approval_status:'pending',deployment_environment:'staging'};
  driftForm:any={model_id:null,drift_score:12,bias_score:8,data_quality_score:94,threshold:30};
  incidentForm:any={model_id:null,title:'AI monitoring incident',category:'model',severity:'medium',root_cause:'',containment:''};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-lifecycle/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت مرکز چرخه عمر AI'});
    this.api.get<any[]>('/ai-lifecycle/lifecycle').subscribe({next:r=>this.lifecycle=r,error:()=>this.lifecycle=[]});
    this.api.get<any[]>('/ai-lifecycle/drift').subscribe({next:r=>this.drift=r,error:()=>this.drift=[]});
    this.api.get<any[]>('/ai-lifecycle/incidents').subscribe({next:r=>this.incidents=r,error:()=>this.incidents=[]});
  }
  scan(){this.api.post<any>('/ai-lifecycle/scan',{}).subscribe({next:r=>{this.message='پایش AI انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'اسکن ناموفق بود'})}
  createLifecycle(){this.api.post<any>('/ai-lifecycle/lifecycle',this.lifecycleForm).subscribe({next:()=>{this.message='چرخه عمر ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت چرخه عمر ناموفق بود'})}
  approve(id:number){this.api.post<any>(`/ai-lifecycle/lifecycle/${id}/approve`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تأیید ناموفق بود'})}
  deploy(id:number){this.api.post<any>(`/ai-lifecycle/lifecycle/${id}/deploy`,{}).subscribe({next:()=>{this.message='مدل مستقر شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'استقرار ناموفق بود'})}
  recordDrift(){this.api.post<any>('/ai-lifecycle/drift',this.driftForm).subscribe({next:()=>{this.message='نتیجه پایش ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت پایش ناموفق بود'})}
  createIncident(){this.api.post<any>('/ai-lifecycle/incidents',this.incidentForm).subscribe({next:()=>{this.message='رخداد AI ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت رخداد ناموفق بود'})}
  resolveIncident(id:number){this.api.post<any>(`/ai-lifecycle/incidents/${id}/resolve`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'رفع رخداد ناموفق بود'})}
}
