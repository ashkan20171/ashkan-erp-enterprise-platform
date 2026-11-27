import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

@Component({selector:'ash-iam',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./iam.component.html',styleUrls:['./iam.component.scss']})
export class IamComponent {
  tab='overview'; loading=false; success=''; error=''; risk:any=null; sessions:any[]=[]; users:any[]=[]; mfa:any=null; ai:any=null;
  password={current_password:'',new_password:'',confirm:''}; mfaCode='';
  constructor(private http:HttpClient){}
  ngOnInit(){this.loadRisk();this.loadSessions();this.loadUsers();this.loadAi();}
  loadRisk(){this.http.get<any>('/api/v1/iam/risk').subscribe({next:r=>this.risk=r,error:e=>this.error=e?.error?.detail||'خطا در تحلیل ریسک'});}
  loadSessions(){this.http.get<any[]>('/api/v1/iam/sessions').subscribe({next:r=>this.sessions=r,error:e=>this.error=e?.error?.detail||'خطا در دریافت نشست‌ها'});}
  loadAi(){this.http.get<any>('/api/v1/iam/ai-audit').subscribe({next:r=>this.ai=r,error:e=>this.error=e?.error?.detail||'AI Audit در دسترس نیست.'});}
  loadUsers(){this.http.get<any[]>('/api/v1/iam/admin/users').subscribe({next:r=>this.users=r,error:()=>{}});}
  setupMfa(){this.http.post<any>('/api/v1/iam/mfa/setup',{}).subscribe({next:r=>{this.mfa=r;this.success='اطلاعات MFA ایجاد شد؛ آن را در Authenticator ثبت و سپس کد را تأیید کنید.'},error:e=>this.error=e?.error?.detail||'راه‌اندازی MFA ناموفق بود.'});}
  verifyMfa(){this.http.post('/api/v1/iam/mfa/verify',{code:this.mfaCode}).subscribe({next:()=>{this.success='احراز هویت چندعاملی فعال شد.';this.mfa=null;this.mfaCode='';this.loadRisk()},error:e=>this.error=e?.error?.detail||'کد MFA صحیح نیست.'});}
  revoke(id:number){this.http.post('/api/v1/iam/sessions/revoke',{session_id:id}).subscribe({next:()=>{this.success='نشست لغو شد.';this.loadSessions()},error:e=>this.error=e?.error?.detail||'لغو نشست ناموفق بود.'});}
  revokeAll(){this.http.post<any>('/api/v1/iam/sessions/revoke-all',{}).subscribe({next:r=>{this.success=`${r.revoked} نشست لغو شد.`;this.loadSessions()},error:e=>this.error=e?.error?.detail||'عملیات ناموفق بود.'});}
  changePassword(){if(this.password.new_password!==this.password.confirm){this.error='تکرار رمز عبور یکسان نیست.';return}this.http.post('/api/v1/iam/password/change',{current_password:this.password.current_password,new_password:this.password.new_password}).subscribe({next:()=>{this.success='رمز عبور تغییر کرد.';this.password={current_password:'',new_password:'',confirm:''}},error:e=>this.error=e?.error?.detail||'تغییر رمز عبور ناموفق بود.'});}
  adminMfa(u:any){this.http.post(`/api/v1/iam/admin/users/${u.id}/mfa?enabled=${!u.mfa_enabled}`,{}).subscribe({next:()=>{this.success='وضعیت MFA کاربر تغییر کرد.';this.loadUsers()},error:e=>this.error=e?.error?.detail||'تغییر MFA ناموفق بود.'});}
  clear(){this.error='';this.success=''}
}
