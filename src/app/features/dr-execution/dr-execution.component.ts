import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-dr-execution',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./dr-execution.component.html',styleUrls:['./dr-execution.component.scss']})
export class DrExecutionComponent {
  data:any={executions:[],approved_runbooks:[],capabilities:{enabled:false,adapters:[]}};
  selected:any=null; runbookId:number|null=null; sourceRunId:number|null=null; confirmation=''; busy=false; message='';
  readonly phrase='EXECUTE_STAGING_RECOVERY';
  get availableAdapters(){return (this.data.capabilities?.adapters||[]).filter((x:any)=>x.available).length;}
  constructor(private api:BackendApiService){this.load();}
  load(){this.api.get<any>('/api/v1/dr-execution/overview').subscribe({next:x=>{this.data=x;if(this.selected?.id)this.open(this.selected.id);},error:e=>this.message=e?.error?.detail||'خطا در دریافت اطلاعات ارکستراسیون'});}
  create(){if(!this.runbookId)return;this.busy=true;this.api.post<any>(`/api/v1/dr-execution/runbooks/${this.runbookId}/executions`,{environment:'staging',dr_run_id:this.sourceRunId||null}).subscribe({next:x=>{this.selected=x;this.message='درخواست اجرای Staging ایجاد شد و در انتظار تأیید مدیر است.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'ایجاد اجرای بازیابی ناموفق بود';this.busy=false;}});}
  open(id:number){this.api.get<any>(`/api/v1/dr-execution/executions/${id}`).subscribe({next:x=>this.selected=x,error:e=>this.message=e?.error?.detail||'دریافت جزئیات اجرا ناموفق بود'});}
  approve(){if(!this.selected)return;this.busy=true;this.api.post<any>(`/api/v1/dr-execution/executions/${this.selected.id}/approve`,{confirmation:this.confirmation}).subscribe({next:x=>{this.selected=x;this.confirmation='';this.message='اجرای Staging تأیید شد؛ برای ادامه، گام بعدی را اجرا کن.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'تأیید اجرا ناموفق بود';this.busy=false;}});}
  advance(){if(!this.selected)return;this.busy=true;this.api.post<any>(`/api/v1/dr-execution/executions/${this.selected.id}/advance`,{}).subscribe({next:x=>{this.selected=x;this.message=x.status==='completed'?'بازیابی Staging با موفقیت تکمیل شد.':x.status==='failed'?'یک Health Gate شکست خورد؛ اجرای مراحل وابسته متوقف شد.':'موج اجرایی بعدی پردازش شد.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'اجرای مرحله ناموفق بود';this.busy=false;}});}
  abort(){if(!this.selected)return;this.busy=true;this.api.post<any>(`/api/v1/dr-execution/executions/${this.selected.id}/abort`,{}).subscribe({next:x=>{this.selected=x;this.message='اجرای بازیابی متوقف شد.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'توقف اجرا ناموفق بود';this.busy=false;}});}
  status(v:string){return ({awaiting_approval:'در انتظار تأیید',approved:'تأییدشده',running:'در حال اجرا',completed:'تکمیل‌شده',failed:'ناموفق',aborted:'متوقف‌شده',pending:'در انتظار',blocked:'مسدود',healthy:'سالم'} as any)[v]||v;}
  date(v:string){return v?new Date(v.endsWith('Z')?v:v+'Z').toLocaleString('fa-IR'):'—';}
}
