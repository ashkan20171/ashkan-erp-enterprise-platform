import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-global-lb',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-global-lb.component.html',styleUrls:['./ai-global-lb.component.scss']})
export class AiGlobalLbComponent {
 overview:any={}; policies:any[]=[]; decisions:any[]=[]; regions:any[]=[]; message=''; selected:number|null=null;
 policy:any={name:'Global Active/Active Policy',strategy:'geo_latency',sticky_sessions:true,active_active:true,failback_enabled:true,latency_weight:.5,capacity_weight:.3,health_weight:.2,active:true};
 route:any={source_region:'',source_country:'',preferred_region:''};
 constructor(private api:BackendApiService){this.refresh()}
 refresh(){this.api.get<any>('/ai-global-lb/overview').subscribe({next:r=>this.overview=r});this.api.get<any[]>('/ai-global-lb/policies').subscribe({next:r=>this.policies=r});this.api.get<any[]>('/ai-global-lb/decisions').subscribe({next:r=>this.decisions=r});this.api.get<any[]>('/ai-global-traffic/regions').subscribe({next:r=>{this.regions=r;if(!this.selected&&r.length)this.selected=r[0].id}})}
 savePolicy(){this.api.post<any>('/ai-global-lb/policies',this.policy).subscribe({next:()=>{this.message='Global Load Balancer Policy ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ذخیره Policy ناموفق بود'})}
 routeTraffic(){this.api.post<any>('/ai-global-lb/route',this.route).subscribe({next:r=>{this.message=`Traffic به ${r.selected_name} هدایت شد.`;this.refresh()},error:e=>this.message=e?.error?.detail||'Global Routing ناموفق بود'})}
 failback(){if(!this.selected)return;this.api.post<any>(`/ai-global-lb/failback/${this.selected}`,{}).subscribe({next:r=>{this.message=`Failback: ${r.to_region}`;this.refresh()},error:e=>this.message=e?.error?.detail||'Failback ناموفق بود'})}
}
