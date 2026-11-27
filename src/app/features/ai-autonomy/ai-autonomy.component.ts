import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-autonomy',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-autonomy.component.html',styleUrls:['./ai-autonomy.component.scss']})
export class AiAutonomyComponent {
  overview:any={}; policies:any[]=[]; actions:any[]=[]; simulation:any=null; message='';
  form:any={name:'Controlled AI Policy',action_type:'*',max_risk_score:35,min_confidence:80,require_human:true};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){this.api.get<any>('/ai-autonomy/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در تحلیل AI'});this.api.get<any[]>('/ai-autonomy/policies').subscribe({next:r=>this.policies=r,error:()=>this.policies=[]});this.api.get<any[]>('/ai-autonomy/actions').subscribe({next:r=>this.actions=r,error:()=>this.actions=[]})}
  simulate(){this.api.post<any>('/ai-autonomy/simulate',{action_type:this.form.action_type,risk_score:this.form.max_risk_score,confidence:this.form.min_confidence}).subscribe({next:r=>{this.simulation=r;this.refresh()},error:e=>this.message=e?.error?.detail||'شبیه‌سازی ناموفق بود'})}
  create(){this.api.post<any>('/ai-autonomy/policies',this.form).subscribe({next:()=>{this.message='Policy ایجاد شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ایجاد Policy ناموفق بود'})}
  toggle(id:number){this.api.post<any>(`/ai-autonomy/policies/${id}/toggle`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تغییر وضعیت ناموفق بود'})}
}
