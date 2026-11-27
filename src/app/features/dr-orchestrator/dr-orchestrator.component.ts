import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-dr-orchestrator',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./dr-orchestrator.component.html',styleUrls:['./dr-orchestrator.component.scss']})
export class DrOrchestratorComponent {
  overview:any={}; plans:any[]=[]; runs:any[]=[]; backups:any[]=[]; steps:any[]=[]; adapters:any={adapters:[],enabled:false}; adapterRuns:any[]=[];
  busy=false; message=''; selectedRun:any=null; validationOverview:any={}; validationPolicies:any[]=[]; validationRuns:any[]=[]; validationPolicy:any={name:'آزمون پیوسته بازیابی',interval_hours:24,max_backup_age_hours:24,enabled:true,require_approval:false}; validationMaxAge=24;
  plan:any={name:'برنامه بازیابی بحران سازمانی',description:'بازیابی مرحله‌ای سرویس‌های حیاتی AshkanERP',target_rto_seconds:900,target_rpo_seconds:300,require_approval:true};
  selectedPlanId:any=''; selectedBackup='';
  constructor(private api:BackendApiService){this.refresh();}
  refresh(){
    this.api.get<any>('/dr-orchestrator/overview').subscribe({next:x=>this.overview=x});
    this.api.get<any[]>('/dr-orchestrator/plans').subscribe({next:x=>{this.plans=x;if(!this.selectedPlanId&&x.length)this.selectedPlanId=x[0].id;}});
    this.api.get<any[]>('/dr-orchestrator/runs').subscribe({next:x=>this.runs=x});
    this.api.get<any[]>('/dr-orchestrator/backups').subscribe({next:x=>{this.backups=x;if(!this.selectedBackup){const b=x.find(y=>y.verified);if(b)this.selectedBackup=b.file;}}});
    this.api.get<any>('/dr-orchestrator/staging-adapters').subscribe({next:x=>this.adapters=x});
    this.api.get<any[]>('/dr-orchestrator/staging-executions').subscribe({next:x=>this.adapterRuns=x});
    this.api.get<any>('/dr-orchestrator/validation/overview').subscribe({next:x=>this.validationOverview=x});
    this.api.get<any[]>('/dr-orchestrator/validation/policies').subscribe({next:x=>this.validationPolicies=x});
    this.api.get<any[]>('/dr-orchestrator/validation/executions').subscribe({next:x=>this.validationRuns=x});
  }
  createBackup(){this.busy=true;this.api.post<any>('/dr-orchestrator/backups/create',{}).subscribe({next:r=>{this.message='نسخه پشتیبان ایجاد شد: '+r.file;this.busy=false;this.selectedBackup=r.file;this.refresh();},error:e=>{this.message=e?.error?.detail||'ایجاد نسخه پشتیبان ناموفق بود';this.busy=false;}});}
  createPlan(){this.busy=true;this.api.post<any>('/dr-orchestrator/plans',this.plan).subscribe({next:r=>{this.message='برنامه بازیابی ایجاد شد.';this.busy=false;this.selectedPlanId=r.id;this.refresh();},error:e=>{this.message=e?.error?.detail||'ایجاد برنامه ناموفق بود';this.busy=false;}});}
  createRun(){if(!this.selectedPlanId)return;this.busy=true;this.api.post<any>(`/dr-orchestrator/plans/${this.selectedPlanId}/runs`,{backup_file:this.selectedBackup}).subscribe({next:r=>{this.selectedRun=r;this.message=r.preflight?.backup_verified?'بررسی اولیه موفق بود؛ اجرای تمرین آماده است.':'بررسی اولیه انجام شد؛ نسخه پشتیبان معتبر پیدا نشد.';this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'ایجاد اجرای بازیابی ناموفق بود';this.busy=false;}});}
  execute(run:any){if(!confirm('این عملیات فقط تمرین شبیه‌سازی‌شده است و هیچ Restore واقعی یا تغییری در زیرساخت انجام نمی‌دهد. ادامه می‌دهید؟'))return;this.busy=true;this.api.post<any>(`/dr-orchestrator/runs/${run.id}/execute`,{approved:true}).subscribe({next:r=>{this.selectedRun=r;this.message=r.status==='completed'?'تمرین بازیابی با موفقیت تکمیل شد.':(r.results?.message||'اجرای بازیابی متوقف شد.');this.busy=false;this.loadSteps(r.id);this.refresh();},error:e=>{this.message=e?.error?.detail||'اجرای تمرین ناموفق بود';this.busy=false;}});}
  loadSteps(id:number){this.api.get<any[]>(`/dr-orchestrator/runs/${id}/steps`).subscribe({next:x=>this.steps=x});}
  restoreToStaging(run:any){if(!confirm('این عملیات Backup را فقط در یک مقصد ایزوله Staging بازیابی می‌کند. مقصد باید اختصاصی و خالی باشد. ادامه می‌دهید؟'))return;const phrase=prompt('برای تأیید دقیقاً عبارت RESTORE_TO_STAGING_ONLY را وارد کنید:');if(phrase!=='RESTORE_TO_STAGING_ONLY')return;this.busy=true;this.api.post<any>(`/dr-orchestrator/runs/${run.id}/staging-restore`,{approved:true,confirmation:phrase}).subscribe({next:r=>{this.message='بازیابی Staging انجام شد: '+r.target_reference;this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'بازیابی Staging ناموفق بود';this.busy=false;}});}
  inspect(run:any){this.selectedRun=run;this.loadSteps(run.id);}
  abort(run:any){this.api.post<any>(`/dr-orchestrator/runs/${run.id}/abort`,{}).subscribe({next:r=>{this.selectedRun=r;this.message='اجرای بازیابی متوقف شد.';this.refresh();},error:e=>this.message=e?.error?.detail||'توقف عملیات ناموفق بود'});}

  createValidationPolicy(){this.busy=true;this.api.post<any>('/dr-orchestrator/validation/policies',this.validationPolicy).subscribe({next:r=>{this.message='سیاست آزمون پیوسته ذخیره شد.';this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'ذخیره سیاست ناموفق بود';this.busy=false;}});}
  validateBackup(file:string){if(!file)return;this.busy=true;this.api.post<any>('/dr-orchestrator/validation/execute',{backup_file:file,max_backup_age_hours:this.validationMaxAge}).subscribe({next:r=>{this.message='نتیجه آزمون: '+r.status+' · RTO '+this.formatSeconds(r.rto_seconds);this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'اعتبارسنجی ناموفق بود';this.busy=false;}});}
  runDueValidations(){this.busy=true;this.api.post<any[]>('/dr-orchestrator/validation/run-due',{}).subscribe({next:r=>{this.message=`${r.length} آزمون زمان‌بندی‌شده اجرا شد.`;this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'اجرای آزمون‌های زمان‌بندی‌شده ناموفق بود';this.busy=false;}});}
  toggleValidationPolicy(p:any){this.api.patch<any>(`/dr-orchestrator/validation/policies/${p.id}/toggle`,{enabled:!p.enabled}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تغییر سیاست ناموفق بود'});}
  approveValidation(id:number){if(!confirm('این تأیید، آزمون بازیابی را فقط در محیط Staging ایزوله اجرا می‌کند. ادامه می‌دهید؟'))return;this.busy=true;this.api.post<any>(`/dr-orchestrator/validation/executions/${id}/approve`,{}).subscribe({next:r=>{this.message='آزمون تأیید و اجرا شد.';this.busy=false;this.refresh();},error:e=>{this.message=e?.error?.detail||'تأیید آزمون ناموفق بود';this.busy=false;}});}
  status(value:string){return ({pending_approval:'در انتظار تأیید',ready:'آماده اجرا',running:'در حال اجرا',completed:'تکمیل‌شده',blocked:'مسدود',failed:'ناموفق',aborted:'متوقف‌شده'} as any)[value]||value;}
  validationStatus(value:string){return ({passed:'موفق',failed:'ناموفق',warning:'هشدار',pending_approval:'در انتظار تأیید',approved_and_executed:'تأیید و اجرا شده'} as any)[value]||value;}
  formatSeconds(value:number){return `${Math.round(value||0)} ثانیه`;}
}
