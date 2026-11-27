import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { YearEndService, Preview, Audit } from './year-end.service';
@Component({selector:'ash-year-end',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./year-end.component.html',styleUrls:['./year-end.component.scss']})
export class YearEndComponent {
 api=inject(YearEndService); periods:any[]=[]; selected=0; preview?:Preview; audit?:Audit; error='';success='';busy=false;
 ngOnInit(){fetch('/api/v1/accounting-core/periods').then(r=>r.json()).then(p=>{this.periods=p;if(p.length){this.selected=p[0].id;this.load()}}).catch(()=>this.error='دوره‌های مالی دریافت نشد.')}
 load(){if(!this.selected)return;this.busy=true;this.api.preview(this.selected).subscribe({next:p=>{this.preview=p;this.busy=false},error:e=>{this.error=e?.error?.detail||'اطلاعات اختتام دریافت نشد.';this.busy=false}});this.api.audit(this.selected).subscribe({next:a=>this.audit=a,error:e=>this.error=e?.error?.detail||'حسابرسی هوشمند انجام نشد.'})}
 close(){if(!this.preview?.can_close||!confirm('اختتام سال مالی انجام شود؟ این عملیات برای دوره انتخاب‌شده غیرقابل برگشت است.'))return;this.api.close(this.selected).subscribe({next:r=>{this.success=r.message;this.load();this.api.audit(this.selected).subscribe(a=>this.audit=a)},error:e=>this.error=e?.error?.detail||'اختتام سال مالی ناموفق بود.'})}
 money(v:number){return Number(v||0)}
}
