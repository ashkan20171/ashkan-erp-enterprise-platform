import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-experiments',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-experiments.component.html',styleUrls:['./ai-experiments.component.scss']})
export class AiExperimentsComponent {
  overview:any={}; experiments:any[]=[]; runs:any[]=[]; message='';
  form:any={name:'Champion vs Challenger',model_id:null,champion_version_id:null,challenger_version_id:null,traffic_percent:10,auto_rollback:true};
  runForm:any={champion_score:90,challenger_score:92,champion_latency_ms:120,challenger_latency_ms:125};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-experiments/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت Experiment Platform'});
    this.api.get<any[]>('/ai-experiments/experiments').subscribe({next:r=>this.experiments=r,error:()=>this.experiments=[]});
    this.api.get<any[]>('/ai-experiments/runs').subscribe({next:r=>this.runs=r,error:()=>this.runs=[]});
  }
  create(){this.api.post<any>('/ai-experiments/experiments',this.form).subscribe({next:()=>{this.message='آزمایش مدل ایجاد شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ایجاد آزمایش ناموفق بود'})}
  start(id:number){this.api.post<any>(`/ai-experiments/experiments/${id}/start`,{}).subscribe({next:()=>{this.message='آزمایش شروع شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'شروع آزمایش ناموفق بود'})}
  stop(id:number){this.api.post<any>(`/ai-experiments/experiments/${id}/stop`,{}).subscribe({next:()=>{this.message='آزمایش متوقف شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'توقف آزمایش ناموفق بود'})}
  run(id:number){this.api.post<any>(`/ai-experiments/experiments/${id}/run`,this.runForm).subscribe({next:r=>{this.message=`نتیجه ارزیابی: ${r.decision}`;this.refresh()},error:e=>this.message=e?.error?.detail||'اجرای ارزیابی ناموفق بود'})}
}
