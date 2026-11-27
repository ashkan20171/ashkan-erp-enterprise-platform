import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-workflow-automation',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./workflow-automation.component.html',styleUrls:['./workflow-automation.component.scss']})
export class WorkflowAutomationComponent {
  private api=inject(BackendApiService);
  data:any={}; rules:any[]=[]; executions:any[]=[]; message=''; loading=false;
  form:any={name:'',event_pattern:'sales.order.created',action_type:'notify',action_config:{message:'سفارش فروش جدید ثبت شد'},enabled:true};
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.api.get<any>('/workflow-automation/overview').subscribe({next:v=>this.data=v,error:()=>{} }); this.api.get<any[]>('/workflow-automation/rules').subscribe({next:v=>{this.rules=v;this.loading=false},error:e=>{this.message=e?.error?.detail||'خطا در دریافت قوانین';this.loading=false}}); this.api.get<any[]>('/workflow-automation/executions').subscribe({next:v=>this.executions=v,error:()=>this.executions=[]});}
  create(){this.api.post<any>('/workflow-automation/rules',this.form).subscribe({next:()=>{this.message='قانون Workflow ایجاد شد';this.form={name:'',event_pattern:'sales.order.created',action_type:'notify',action_config:{message:'سفارش فروش جدید ثبت شد'},enabled:true};this.refresh()},error:e=>this.message=e?.error?.detail||'ایجاد قانون ناموفق بود'});}
  toggle(id:number){this.api.patch<any>(`/workflow-automation/rules/${id}/toggle`,{}).subscribe({next:()=>this.refresh(),error:e=>this.message=e?.error?.detail||'تغییر وضعیت ناموفق بود'});}
  remove(id:number){this.api.delete<any>(`/workflow-automation/rules/${id}`).subscribe({next:()=>this.refresh(),error:(e: any)=>this.message=e?.error?.detail||'حذف ناموفق بود'});}
}
