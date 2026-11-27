import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
@Component({selector:'ash-security',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./security.component.html',styleUrls:['./security.component.scss']})
export class SecurityComponent {
 data:any={policy:{password_min_length:12,max_failed_attempts:5,lockout_minutes:15,session_minutes:60,require_mfa:false},users:0,locked_users:0,mfa_users:0,recent_events:[]}; success=''; error=''; busy=false;
 constructor(private http:HttpClient){} ngOnInit(){this.load()}
 load(){this.busy=true;this.http.get<any>('/api/v1/security/overview').subscribe({next:r=>{this.data=r;this.busy=false},error:e=>{this.error=e?.error?.detail||'اطلاعات امنیتی دریافت نشد.';this.busy=false}})}
 save(){this.http.post('/api/v1/security/policy',this.data.policy).subscribe({next:()=>{this.success='سیاست امنیتی ذخیره شد.';this.load()},error:e=>this.error=e?.error?.detail||'ذخیره سیاست امنیتی ناموفق بود.'})}
}
