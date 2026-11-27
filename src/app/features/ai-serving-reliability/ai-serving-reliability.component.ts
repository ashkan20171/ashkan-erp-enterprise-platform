import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-serving-reliability',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-serving-reliability.component.html',styleUrls:['./ai-serving-reliability.component.scss']})
export class AiServingReliabilityComponent {
  overview:any={}; endpoints:any[]=[]; policies:any[]=[]; slos:any[]=[]; incidents:any[]=[]; circuits:any[]=[]; message=''; selected:number|null=null;
  policy:any={min_replicas:1,max_replicas:10,target_latency_ms:800,target_error_rate:2,target_saturation:70,scale_up_step:1,scale_down_step:1,enabled:true};
  metrics:any={latency_ms:120,error_rate:0.5,saturation:35}; slo:any={availability_target:99.9,latency_target_ms:800,error_budget_percent:0.1,current_error_rate:0.5,current_latency_ms:120}; circuit:any={fallback_endpoint_id:null,failure_threshold:3,consecutive_failures:0,enabled:true}; incident:any={severity:'medium',category:'reliability',detail:'Serving reliability issue'};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-serving/reliability/overview').subscribe({next:r=>this.overview=r});
    this.api.get<any[]>('/ai-serving/endpoints').subscribe({next:r=>{this.endpoints=r;if(!this.selected&&r.length)this.selected=r[0].id}});
    this.api.get<any[]>('/ai-serving/reliability/policies').subscribe({next:r=>this.policies=r});
    this.api.get<any[]>('/ai-serving/reliability/slos').subscribe({next:r=>this.slos=r});
    this.api.get<any[]>('/ai-serving/reliability/incidents').subscribe({next:r=>this.incidents=r});
    this.api.get<any[]>('/ai-serving/reliability/circuits').subscribe({next:r=>this.circuits=r});
  }
  run(path:string,body:any,msg:string){if(!this.selected)return;this.api.post<any>(`/ai-serving/reliability/endpoints/${this.selected}/${path}`,body).subscribe({next:r=>{this.message=msg;this.refresh()},error:e=>this.message=e?.error?.detail||'عملیات ناموفق بود'})}
  savePolicy(){this.run('policy',this.policy,'سیاست Autoscaling ذخیره شد.')}
  autoscale(){this.run('autoscale',this.metrics,'تصمیم Autoscaling محاسبه شد.')}
  saveSlo(){this.run('slo',this.slo,'SLO و Error Budget به‌روزرسانی شد.')}
  saveCircuit(){this.run('circuit',this.circuit,'Circuit Breaker به‌روزرسانی شد.')}
  createIncident(){this.run('incidents',this.incident,'رخداد Serving ثبت شد.')}
  resolve(id:number){this.api.post<any>(`/ai-serving/reliability/incidents/${id}/resolve`,{}).subscribe({next:()=>{this.message='رخداد حل شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'رفع رخداد ناموفق بود'})}
}
