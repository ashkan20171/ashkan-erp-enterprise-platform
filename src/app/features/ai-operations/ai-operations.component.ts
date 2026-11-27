import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-operations',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-operations.component.html',styleUrls:['./ai-operations.component.scss']})
export class AiOperationsComponent {
  private api=inject(BackendApiService); overview:any=null; decisions:any[]=[]; simulation:any=null; message=''; loading=false;
  scenario={risk_factor:0.9,volume_factor:1};
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.api.get<any>('/ai-operations/overview').subscribe({next:r=>{this.overview=r;this.loading=false},error:e=>{this.message=e?.error?.detail||'تحلیل AI ناموفق بود';this.loading=false}}); this.api.get<any[]>('/ai-operations/decisions').subscribe({next:r=>this.decisions=r,error:()=>this.decisions=[]});}
  decide(rec:any){this.api.post<any>('/ai-operations/decisions',{decision_type:'process_action',recommendation:rec}).subscribe({next:r=>{this.message=r.human_required?'تصمیم ثبت شد و تأیید انسانی لازم است.':'تصمیم آماده اجراست.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت تصمیم ناموفق بود'});}
  simulate(){this.api.post<any>('/ai-operations/simulate',this.scenario).subscribe({next:r=>this.simulation=r,error:e=>this.message=e?.error?.detail||'شبیه‌سازی ناموفق بود'});}
  riskClass(v:number){return v>=70?'critical':v>=40?'high':'low';}
}
