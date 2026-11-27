import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-edge-gateway',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-edge-gateway.component.html',styleUrls:['./ai-edge-gateway.component.scss']})
export class AiEdgeGatewayComponent {
 overview:any={}; policies:any[]=[]; decisions:any[]=[]; events:any[]=[]; regions:any[]=[]; selected:number|null=null; message='';
 policy:any={name:'Global Edge Gateway Policy',strategy:'geo_latency',dns_ttl_seconds:30,health_threshold:80,latency_threshold_ms:1200,failover_enabled:true,edge_enabled:true,active:true};
 query:any={client_country:'',client_region:'',policy_id:null};
 constructor(private api:BackendApiService){this.refresh()}
 refresh(){this.api.get<any>('/ai-edge-gateway/overview').subscribe({next:r=>this.overview=r});this.api.get<any[]>('/ai-edge-gateway/policies').subscribe({next:r=>this.policies=r});this.api.get<any[]>('/ai-edge-gateway/decisions').subscribe({next:r=>this.decisions=r});this.api.get<any[]>('/ai-edge-gateway/events').subscribe({next:r=>this.events=r});this.api.get<any[]>('/ai-global-traffic/regions').subscribe({next:r=>{this.regions=r;if(!this.selected&&r.length)this.selected=r[0].id}})}
 savePolicy(){this.api.post<any>('/ai-edge-gateway/policies',this.policy).subscribe({next:()=>{this.message='Global Edge Gateway Policy ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ذخیره Policy ناموفق بود'})}
 resolve(){this.api.post<any>('/ai-edge-gateway/dns/resolve',this.query).subscribe({next:r=>{this.message=`DNS به ${r.selected_name} هدایت شد: ${r.dns_record}`;this.refresh()},error:e=>this.message=e?.error?.detail||'DNS Routing ناموفق بود'})}
 failover(){if(!this.selected)return;this.api.post<any>(`/ai-edge-gateway/failover/${this.selected}`,{}).subscribe({next:r=>{this.message=`Edge Failover: ${r.from_region} → ${r.to_region}`;this.refresh()},error:e=>this.message=e?.error?.detail||'Failover ناموفق بود'})}
}
