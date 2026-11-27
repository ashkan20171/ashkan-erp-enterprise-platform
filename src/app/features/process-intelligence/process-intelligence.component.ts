import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-process-intelligence',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./process-intelligence.component.html',styleUrls:['./process-intelligence.component.scss']})
export class ProcessIntelligenceComponent {
 private api=inject(BackendApiService); report:any=null; scenarios:any[]=[]; twin:any=null; loading=false; message=''; scenario={name:'سناریوی افزایش حجم',volume_factor:1.5,resource_factor:1,sla_factor:1};
 ngOnInit(){this.refresh()}
 refresh(){this.loading=true;this.api.get<any>('/process-intelligence/analyze').subscribe({next:r=>{this.report=r;this.loading=false},error:e=>{this.message=e?.error?.detail||'تحلیل فرآیند ناموفق بود';this.loading=false}});this.api.get<any[]>('/process-intelligence/digital-twin/history').subscribe({next:r=>this.scenarios=r,error:()=>this.scenarios=[]})}
 simulate(){this.api.post<any>('/process-intelligence/digital-twin/simulate',this.scenario).subscribe({next:r=>{this.twin=r;this.refresh()},error:e=>this.message=e?.error?.detail||'شبیه‌سازی ناموفق بود'})}
}
