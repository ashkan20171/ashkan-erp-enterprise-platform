import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-serving',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-serving.component.html',styleUrls:['./ai-serving.component.scss']})
export class AiServingComponent {
  overview:any={}; endpoints:any[]=[]; probes:any[]=[]; actions:any[]=[]; message='';
  form:any={name:'Ashkan AI Production Endpoint',model_id:null,version_id:null,environment:'production',strategy:'standard',traffic_percent:100,replicas:2,endpoint_url:''};
  probeForm:any={endpoint_id:null,latency_ms:120,error_rate:0.5,saturation:35}; scaleForm:any={replicas:2}; trafficForm:any={endpoint_id:null,traffic_percent:100};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-serving/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت Serving Control Plane'});
    this.api.get<any[]>('/ai-serving/endpoints').subscribe({next:r=>this.endpoints=r,error:()=>this.endpoints=[]});
    this.api.get<any[]>('/ai-serving/probes').subscribe({next:r=>this.probes=r,error:()=>this.probes=[]});
    this.api.get<any[]>('/ai-serving/actions').subscribe({next:r=>this.actions=r,error:()=>this.actions=[]});
  }
  create(){this.api.post<any>('/ai-serving/endpoints',this.form).subscribe({next:()=>{this.message='Endpoint سرویس AI ایجاد شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ایجاد Endpoint ناموفق بود'})}
  probe(id:number){this.api.post<any>(`/ai-serving/endpoints/${id}/probe`,this.probeForm).subscribe({next:r=>{this.message=`Health Probe: ${r.health}`;this.refresh()},error:e=>this.message=e?.error?.detail||'Probe ناموفق بود'})}
  scale(id:number){this.api.post<any>(`/ai-serving/endpoints/${id}/scale`,this.scaleForm).subscribe({next:()=>{this.message='ظرفیت Endpoint به‌روزرسانی شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'Scale ناموفق بود'})}
  traffic(id:number){this.api.post<any>(`/ai-serving/endpoints/${id}/traffic`,this.trafficForm).subscribe({next:()=>{this.message='Traffic Policy به‌روزرسانی شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'Traffic update ناموفق بود'})}
  toggle(id:number){this.api.post<any>(`/ai-serving/endpoints/${id}/toggle`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تغییر وضعیت ناموفق بود'})}
  rollback(id:number){this.api.post<any>(`/ai-serving/endpoints/${id}/rollback`,{}).subscribe({next:()=>{this.message='Rollback کنترل‌شده انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'Rollback ناموفق بود'})}
}
