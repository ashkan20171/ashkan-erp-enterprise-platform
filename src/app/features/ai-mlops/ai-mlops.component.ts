import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-ai-mlops',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-mlops.component.html',styleUrls:['./ai-mlops.component.scss']})
export class AiMlopsComponent {
  overview:any={}; versions:any[]=[]; deployments:any[]=[]; evaluations:any[]=[]; message='';
  versionForm:any={model_id:null,version:'1.0.0',artifact_uri:'',};
  evalForm:any={model_id:null,version_id:null,accuracy:90,safety:90,latency_ms:120,drift_score:10};
  deployForm:any={version_id:null,environment:'staging',strategy:'standard',traffic_percent:100};
  constructor(private api:BackendApiService){this.refresh()}
  refresh(){
    this.api.get<any>('/ai-mlops/overview').subscribe({next:r=>this.overview=r,error:e=>this.message=e?.error?.detail||'خطا در دریافت مرکز MLOps'});
    this.api.get<any[]>('/ai-mlops/versions').subscribe({next:r=>this.versions=r,error:()=>this.versions=[]});
    this.api.get<any[]>('/ai-mlops/deployments').subscribe({next:r=>this.deployments=r,error:()=>this.deployments=[]});
    this.api.get<any[]>('/ai-mlops/evaluations').subscribe({next:r=>this.evaluations=r,error:()=>this.evaluations=[]});
  }
  createVersion(){this.api.post<any>('/ai-mlops/versions',this.versionForm).subscribe({next:()=>{this.message='نسخه مدل ثبت شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'ثبت نسخه ناموفق بود'})}
  promote(id:number,target='approved'){this.api.post<any>(`/ai-mlops/versions/${id}/promote`,{target}).subscribe({next:()=>{this.message='نسخه ارتقا یافت.';this.refresh()},error:e=>this.message=e?.error?.detail||'ارتقا ناموفق بود'})}
  evaluate(){this.api.post<any>('/ai-mlops/evaluations',this.evalForm).subscribe({next:r=>{this.message=`ارزیابی انجام شد: ${r.decision}`;this.refresh()},error:e=>this.message=e?.error?.detail||'ارزیابی ناموفق بود'})}
  deploy(){this.api.post<any>('/ai-mlops/deployments',this.deployForm).subscribe({next:()=>{this.message='Deployment انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'استقرار ناموفق بود'})}
  rollback(id:number){this.api.post<any>(`/ai-mlops/deployments/${id}/rollback`,{}).subscribe({next:()=>{this.message='Rollback انجام شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'Rollback ناموفق بود'})}
}
