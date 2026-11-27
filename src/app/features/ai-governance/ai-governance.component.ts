import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-governance',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-governance.component.html',styleUrls:['./ai-governance.component.scss']})
export class AiGovernanceComponent {
  overview:any={}; policies:any[]=[]; reviews:any[]=[]; explanation:any=null; message='';
  form:any={name:'AI Governance Policy',action_type:'*',max_risk_score:40,min_confidence:70,explainability_required:true,human_approval_required:true};
  explainForm:any={action_type:'monitor',risk_score:30,confidence:80};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-governance/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت Governance'});
    this.api.get<any[]>('/ai-governance/policies').subscribe({next:r=>this.policies=r,error:()=>this.policies=[]});
    this.api.get<any[]>('/ai-governance/reviews').subscribe({next:r=>this.reviews=r,error:()=>this.reviews=[]});
  }
  create(){this.api.post<any>('/ai-governance/policies',this.form).subscribe({next:()=>{this.message='Policy ایجاد شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ایجاد Policy ناموفق بود'})}
  toggle(id:number){this.api.post<any>(`/ai-governance/policies/${id}/toggle`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تغییر وضعیت ناموفق بود'})}
  explain(){this.api.post<any>('/ai-governance/explain',this.explainForm).subscribe({next:r=>this.explanation=r,error:e=>this.message=e?.error?.detail||'توضیح تصمیم ناموفق بود'})}
  review(decision:string){if(!this.explanation)return; this.api.post<any>('/ai-governance/reviews',{action_type:this.explanation.action_type,decision,risk_score:this.explanation.risk_score,confidence:this.explanation.confidence,explanation:this.explanation.explanation,feedback:{guardrail:this.explanation.guardrail}}).subscribe({next:()=>{this.message='بازبینی تصمیم ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت بازبینی ناموفق بود'})}
}
