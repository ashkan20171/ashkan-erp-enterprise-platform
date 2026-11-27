import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

@Component({selector:'ash-governance',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./governance.component.html',styleUrls:['./governance.component.scss']})
export class GovernanceComponent {
  tab='overview'; overview:any=null; controls:any[]=[]; findings:any[]=[]; exceptions:any[]=[]; success=''; error=''; loading=false;
  exception={control_code:'',subject:'',reason:'',expires_days:30};
  constructor(private http:HttpClient){}
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.error=''; this.http.get<any>('/api/v1/governance/overview').subscribe({next:r=>this.overview=r,error:e=>this.error=e?.error?.detail||'خطا در دریافت وضعیت انطباق'}); this.http.get<any[]>('/api/v1/governance/controls').subscribe({next:r=>this.controls=r}); this.http.get<any>('/api/v1/governance/scan').subscribe({next:r=>this.findings=r.findings||[],error:e=>this.error=e?.error?.detail||'خطا در اسکن'}); this.http.get<any[]>('/api/v1/governance/exceptions').subscribe({next:r=>{this.exceptions=r;this.loading=false},error:()=>this.loading=false});}
  toggle(c:any){this.http.post(`/api/v1/governance/controls/${c.id}`,{enabled:!c.enabled}).subscribe({next:()=>{c.enabled=!c.enabled;this.success='کنترل انطباق به‌روزرسانی شد.'},error:e=>this.error=e?.error?.detail||'عملیات ناموفق بود.'});}
  createException(){if(!this.exception.control_code||!this.exception.subject||!this.exception.reason){this.error='تمام فیلدهای درخواست استثنا را تکمیل کنید.';return;} this.http.post<any>('/api/v1/governance/exceptions',this.exception).subscribe({next:()=>{this.success='درخواست استثنا ثبت شد و منتظر تأیید مدیر است.';this.exception={control_code:'',subject:'',reason:'',expires_days:30};this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت استثنا ناموفق بود.'});}
  approve(id:number){this.http.post(`/api/v1/governance/exceptions/${id}/approve`,{}).subscribe({next:()=>{this.success='استثنا تأیید شد.';this.refresh()},error:e=>this.error=e?.error?.detail||'تأیید ناموفق بود.'});}
  clear(){this.success='';this.error='';}
}
