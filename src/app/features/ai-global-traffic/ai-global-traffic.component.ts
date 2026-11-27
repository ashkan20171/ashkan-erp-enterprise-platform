import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-global-traffic',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-global-traffic.component.html',styleUrls:['./ai-global-traffic.component.scss']})
export class AiGlobalTrafficComponent {
 overview:any={}; regions:any[]=[]; policies:any[]=[]; events:any[]=[]; message=''; selected:number|null=null;
 region:any={name:'EU Central',code:'eu-central',endpoint_id:null,weight:50,capacity:100,enabled:true};
 probe:any={latency_ms:120,error_rate:0.5,capacity:90};
 policy:any={name:'Global AI Traffic Policy',strategy:'weighted',health_threshold:80,latency_threshold_ms:1200,error_threshold:5,failover_enabled:true,active:true};
 constructor(private api:BackendApiService){this.refresh()}
 refresh(){this.api.get<any>('/ai-global-traffic/overview').subscribe({next:r=>this.overview=r});this.api.get<any[]>('/ai-global-traffic/regions').subscribe({next:r=>{this.regions=r;if(!this.selected&&r.length)this.selected=r[0].id}});this.api.get<any[]>('/ai-global-traffic/policies').subscribe({next:r=>this.policies=r});this.api.get<any[]>('/ai-global-traffic/events').subscribe({next:r=>this.events=r});}
 register(){this.api.post<any>('/ai-global-traffic/regions',this.region).subscribe({next:()=>{this.message='Region ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت Region ناموفق بود'})}
 probeRegion(){if(!this.selected)return;this.api.post<any>(`/ai-global-traffic/regions/${this.selected}/probe`,this.probe).subscribe({next:()=>{this.message='Health Probe منطقه انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'Probe ناموفق بود'})}
 savePolicy(){this.api.post<any>('/ai-global-traffic/policies',this.policy).subscribe({next:()=>{this.message='Global Traffic Policy ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ذخیره Policy ناموفق بود'})}
 route(){this.api.post<any>('/ai-global-traffic/route',{}).subscribe({next:r=>{this.message=`Traffic به ${r.selected_name} هدایت شد.`;this.refresh()},error:e=>this.message=e?.error?.detail||'Routing ناموفق بود'})}
 failover(){if(!this.selected)return;this.api.post<any>(`/ai-global-traffic/failover/${this.selected}`,{}).subscribe({next:r=>{this.message=`Failover: ${r.from_region} → ${r.to_region}`;this.refresh()},error:e=>this.message=e?.error?.detail||'Failover ناموفق بود'})}
}
