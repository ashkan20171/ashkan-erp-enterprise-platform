import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-risk',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-risk.component.html',styleUrls:['./ai-risk.component.scss']})
export class AiRiskComponent {
  overview:any={}; models:any[]=[]; findings:any[]=[]; evaluations:any[]=[]; message='';
  model:any={name:'Ashkan AI Model',provider:'Internal',model_name:'enterprise-model',environment:'production',data_classification:'internal',risk_score:20};
  evaluation:any={model_id:null,accuracy_score:90,safety_score:90,explainability_score:85,drift_score:10};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-risk/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت مرکز ریسک AI'});
    this.api.get<any[]>('/ai-risk/models').subscribe({next:r=>this.models=r,error:()=>this.models=[]});
    this.api.get<any[]>('/ai-risk/findings').subscribe({next:r=>this.findings=r,error:()=>this.findings=[]});
    this.api.get<any[]>('/ai-risk/evaluations').subscribe({next:r=>this.evaluations=r,error:()=>this.evaluations=[]});
  }
  scan(){this.api.post<any>('/ai-risk/scan',{}).subscribe({next:r=>{this.message='اسکن مستمر AI انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'اسکن ناموفق بود'})}
  createModel(){this.api.post<any>('/ai-risk/models',this.model).subscribe({next:()=>{this.message='مدل AI ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت مدل ناموفق بود'})}
  resolve(id:number){this.api.post<any>(`/ai-risk/findings/${id}/resolve`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'رفع Finding ناموفق بود'})}
  evaluate(){this.api.post<any>('/ai-risk/evaluations',this.evaluation).subscribe({next:r=>{this.message=`ارزیابی ${r.status} با امتیاز ${r.overall_score} ثبت شد.`;this.refresh()},error:e=>this.message=e?.error?.detail||'ارزیابی ناموفق بود'})}
}
