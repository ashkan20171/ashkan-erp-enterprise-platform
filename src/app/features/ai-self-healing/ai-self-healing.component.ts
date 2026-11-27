import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-self-healing',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-self-healing.component.html',styleUrls:['./ai-self-healing.component.scss']})
export class AiSelfHealingComponent {
 overview:any={}; policies:any[]=[]; incidents:any[]=[]; message='';
 form:any={name:'Global Self-Healing Policy',error_threshold:8,latency_threshold_ms:1500,recovery_error_threshold:3,cooldown_minutes:10,require_approval:true};
 recovery:any={health:'healthy',error_rate:1,latency_ms:300};
 constructor(private api:BackendApiService){this.refresh()}
 refresh(){this.api.get<any>('/api/v1/ai-self-healing/overview').subscribe({next:x=>this.overview=x});this.api.get<any[]>('/api/v1/ai-self-healing/policies').subscribe({next:x=>this.policies=x});this.api.get<any[]>('/api/v1/ai-self-healing/incidents').subscribe({next:x=>this.incidents=x})}
 createPolicy(){this.api.post<any>('/api/v1/ai-self-healing/policies',this.form).subscribe({next:()=>{this.message='سیاست بازیابی ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ذخیره سیاست ناموفق بود'})}
 scan(){this.api.post<any[]>('/api/v1/ai-self-healing/scan',{}).subscribe({next:x=>{this.message=`اسکن کامل شد؛ ${x.length} رخداد شناسایی یا به‌روزرسانی شد.`;this.refresh()},error:e=>this.message=e?.error?.detail||'اسکن ناموفق بود'})}
 failover(id:number,approve=false){this.api.post<any>(`/api/v1/ai-self-healing/incidents/${id}/failover`,{approve}).subscribe({next:x=>{this.message=`وضعیت Failover: ${x.status}`;this.refresh()},error:e=>this.message=e?.error?.detail||'Failover انجام نشد'})}
 recover(id:number){this.api.post<any>(`/api/v1/ai-self-healing/incidents/${id}/recover`,this.recovery).subscribe({next:x=>{this.message=`بازیابی منطقه انجام شد: ${x.status}`;this.refresh()},error:e=>this.message=e?.error?.detail||'بازیابی انجام نشد'})}
}
