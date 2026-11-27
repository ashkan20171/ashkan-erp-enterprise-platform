import { CommonModule } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
interface Incident { id:number; title:string; service:string; severity:string; status:string; owner:string; description:string; created_at:string; }
interface Target { id:number; service:string; availability_target:number; response_time_target_ms:number; error_budget_percent:number; }
interface Overview { open_incidents:number; critical_incidents:number; resolved_30d:number; incidents_30d:number; targets:Target[]; recent_incidents:Incident[]; }
@Component({selector:'app-reliability',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./reliability.component.html',styleUrls:['./reliability.component.scss']})
export class ReliabilityComponent implements OnInit {
 private api=inject(BackendApiService); data:Overview|null=null; incidents:Incident[]=[]; error=''; success='';
 form={title:'',service:'ERP Core',severity:'medium',description:''}; ngOnInit(){this.refresh();}
 refresh(){this.error='';this.api.get<Overview>('/reliability/overview').subscribe({next:v=>{this.data=v;this.api.get<Incident[]>('/reliability/incidents').subscribe({next:x=>this.incidents=x,error:e=>this.error=e?.error?.detail||'خطا در دریافت رخدادها'});},error:e=>this.error=e?.error?.detail||'ارتباط با Backend برقرار نشد'});}
 create(){if(this.form.title.trim().length<4)return;this.api.post<Incident>('/reliability/incidents',this.form).subscribe({next:()=>{this.success='رخداد با موفقیت ثبت شد';this.form={title:'',service:'ERP Core',severity:'medium',description:''};this.refresh();},error:e=>this.error=e?.error?.detail||'ثبت رخداد ناموفق بود'});}
 resolve(item:Incident){this.api.patch<Incident>(`/reliability/incidents/${item.id}`,{status:'resolved'}).subscribe({next:()=>{this.success='رخداد بسته شد';this.refresh();},error:e=>this.error=e?.error?.detail||'تغییر وضعیت ناموفق بود'});}
}
