import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-autonomous-traffic',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-autonomous-traffic.component.html',styleUrls:['./ai-autonomous-traffic.component.scss']})
export class AiAutonomousTrafficComponent {
 overview:any={}; policies:any[]=[]; actions:any[]=[]; message=''; simulation:any=null;
 form:any={name:'Global Traffic Guardrails',autonomy_mode:'approval',min_confidence:85,max_risk:'medium',cooldown_minutes:15,max_weight_change:20,rollback_error_threshold:8};
 constructor(private api:BackendApiService){this.refresh()}
 refresh(){this.api.get<any>('/api/v1/ai-autonomous-traffic/overview').subscribe({next:x=>this.overview=x});this.api.get<any[]>('/api/v1/ai-autonomous-traffic/policies').subscribe({next:x=>this.policies=x});this.api.get<any[]>('/api/v1/ai-autonomous-traffic/actions').subscribe({next:x=>this.actions=x})}
 createPolicy(){this.api.post<any>('/api/v1/ai-autonomous-traffic/policies',this.form).subscribe({next:()=>{this.message='سیاست حفاظتی ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'خطا در ذخیره سیاست'})}
 simulate(){this.api.post<any>('/api/v1/ai-autonomous-traffic/simulate',{}).subscribe({next:x=>{this.simulation=x;this.message='شبیه‌سازی با موفقیت انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'خطا در شبیه‌سازی'})}
 execute(id:number,approve=false){this.api.post<any>(`/api/v1/ai-autonomous-traffic/execute/${id}`,{approve}).subscribe({next:x=>{this.message=`وضعیت اقدام: ${x.status}`;this.refresh()},error:e=>this.message=e?.error?.detail||'اجرا انجام نشد'})}
 monitor(id:number){this.api.post<any>(`/api/v1/ai-autonomous-traffic/monitor/${id}`,{}).subscribe({next:x=>{this.message=x.rolled_back?'افت عملکرد شناسایی شد؛ Rollback خودکار انجام شد.':'عملکرد در محدوده مجاز است.';this.refresh()},error:e=>this.message=e?.error?.detail||'پایش انجام نشد'})}
 rollback(id:number){this.api.post<any>(`/api/v1/ai-autonomous-traffic/rollback/${id}`,{}).subscribe({next:x=>{this.message=`بازگشت انجام شد: ${x.status}`;this.refresh()},error:e=>this.message=e?.error?.detail||'بازگشت انجام نشد'})}
}
