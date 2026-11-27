import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

@Component({selector:'ash-data-governance',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./data-governance.component.html',styleUrls:['./data-governance.component.scss']})
export class DataGovernanceComponent {
  tab='overview'; loading=false; success=''; error=''; overview:any={}; issues:any[]=[]; requests:any[]=[];
  policy={retention_days:365,quality_threshold:90,classify_customer_data:true,classify_financial_data:true};
  request={request_type:'access',subject:'',reason:''};
  constructor(private http:HttpClient){}
  ngOnInit(){this.loadAll()}
  loadAll(){this.loadOverview();this.loadIssues();this.loadRequests()}
  loadOverview(){this.http.get<any>('/api/v1/data-governance/overview').subscribe({next:r=>{this.overview=r;this.policy.retention_days=r.retention_days||365;this.policy.quality_threshold=r.threshold||90},error:e=>this.error=e?.error?.detail||'دریافت وضعیت حاکمیت داده ناموفق بود.'})}
  loadIssues(){this.http.get<any[]>('/api/v1/data-governance/issues').subscribe({next:r=>this.issues=r,error:e=>this.error=e?.error?.detail||'دریافت خطاهای کیفیت داده ناموفق بود.'})}
  loadRequests(){this.http.get<any[]>('/api/v1/data-governance/privacy').subscribe({next:r=>this.requests=r,error:e=>this.error=e?.error?.detail||'دریافت درخواست‌های حریم خصوصی ناموفق بود.'})}
  scan(){this.loading=true;this.http.post<any>('/api/v1/data-governance/scan',{}).subscribe({next:r=>{this.success=`اسکن کیفیت داده انجام شد؛ ${r.issues_found} مورد نیازمند بررسی است.`;this.loading=false;this.loadAll()},error:e=>{this.error=e?.error?.detail||'اسکن انجام نشد.';this.loading=false}})}
  savePolicy(){this.http.post('/api/v1/data-governance/policy',this.policy).subscribe({next:()=>{this.success='سیاست حاکمیت داده ذخیره شد.';this.loadOverview()},error:e=>this.error=e?.error?.detail||'ذخیره سیاست ناموفق بود.'})}
  createRequest(){if(!this.request.subject.trim()||!this.request.reason.trim()){this.error='موضوع و دلیل درخواست الزامی است.';return}this.http.post('/api/v1/data-governance/privacy',this.request).subscribe({next:()=>{this.success='درخواست حریم خصوصی ثبت شد.';this.request={request_type:'access',subject:'',reason:''};this.loadRequests()},error:e=>this.error=e?.error?.detail||'ثبت درخواست ناموفق بود.'})}
  approve(id:number){this.http.post(`/api/v1/data-governance/privacy/${id}/approve`,{}).subscribe({next:()=>{this.success='درخواست تأیید شد.';this.loadRequests()},error:e=>this.error=e?.error?.detail||'تأیید ناموفق بود.'})}
  complete(id:number){this.http.post(`/api/v1/data-governance/privacy/${id}/complete`,{}).subscribe({next:()=>{this.success='درخواست تکمیل شد.';this.loadRequests()},error:e=>this.error=e?.error?.detail||'تکمیل درخواست ناموفق بود.'})}
  clear(){this.error='';this.success=''}
}
