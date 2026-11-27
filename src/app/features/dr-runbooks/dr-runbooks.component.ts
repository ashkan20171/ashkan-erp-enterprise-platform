import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-dr-runbooks',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./dr-runbooks.component.html',styleUrls:['./dr-runbooks.component.scss']})
export class DrRunbooksComponent {
  data:any={runbooks:[],simulations:[]}; busy=false; message=''; name=''; incident='regional_outage'; scenario='regional_outage';
  constructor(private api:BackendApiService){this.load();}
  load(){this.api.get<any>('/api/v1/dr-runbooks/overview').subscribe({next:x=>this.data=x,error:e=>this.message=e?.error?.detail||'خطا در دریافت Runbookها'});}
  generate(){this.busy=true;this.message='';this.api.post<any>('/api/v1/dr-runbooks/generate',{name:this.name,incident_type:this.incident}).subscribe({next:x=>{this.message='Runbook با موفقیت تولید شد.';this.name='';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'تولید Runbook ناموفق بود';this.busy=false;}});}
  simulate(id:number){this.busy=true;this.api.post<any>(`/api/v1/dr-runbooks/${id}/simulate`,{scenario:this.scenario}).subscribe({next:x=>{this.message=`شبیه‌سازی #${x.id}: ${x.status}`;this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'شبیه‌سازی ناموفق بود';this.busy=false;}});}
  approve(id:number){this.busy=true;this.api.post<any>(`/api/v1/dr-runbooks/${id}/approve`,{}).subscribe({next:()=>{this.message='Runbook تأیید شد؛ اجرای واقعی همچنان خارج از این مرحله است.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'تأیید ناموفق بود';this.busy=false;}});}
  label(v:string){return ({regional_outage:'قطعی منطقه‌ای',database_corruption:'فساد دیتابیس',ransomware_recovery:'بازیابی پس از باج‌افزار',redis_failure:'اختلال Redis',application_outage:'قطعی برنامه'} as any)[v]||v;}
  date(v:string){return v?new Date(v+'Z').toLocaleString('fa-IR'):'—';}
}
