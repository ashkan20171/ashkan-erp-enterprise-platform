import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-bpm-optimization',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./bpm-optimization.component.html',styleUrls:['./bpm-optimization.component.scss']})
export class BpmOptimizationComponent {
  private api=inject(BackendApiService);
  report:any=null; history:any[]=[]; decisions:any[]=[]; simulation:any=null; message=''; loading=false;
  scenario={sla_factor:0.75,approval_factor:0.70,retry_factor:0.75};
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.api.get<any>('/bpm-optimization/analyze').subscribe({next:r=>{this.report=r;this.loading=false},error:e=>{this.message=e?.error?.detail||'تحلیل BPM ناموفق بود';this.loading=false}}); this.api.get<any[]>('/bpm-optimization/history').subscribe({next:r=>this.history=r,error:()=>this.history=[]}); this.api.get<any[]>('/bpm-optimization/decisions').subscribe({next:r=>this.decisions=r,error:()=>this.decisions=[]});}
  simulate(){this.api.post<any>('/bpm-optimization/simulate',this.scenario).subscribe({next:r=>this.simulation=r,error:e=>this.message=e?.error?.detail||'شبیه‌سازی ناموفق بود'});}
  accept(rec:any){if(!this.report)return; this.api.post<any>('/bpm-optimization/decisions',{run_id:this.report.id,title:rec.title,decision:'accepted',owner:'process-owner',notes:rec.detail}).subscribe({next:()=>{this.message='تصمیم بهینه‌سازی ثبت شد';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت تصمیم ناموفق بود'});}
  severityClass(s:string){return s==='critical'?'critical':s==='high'?'high':s==='medium'?'medium':'low';}
}
