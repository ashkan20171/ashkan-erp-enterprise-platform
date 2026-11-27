import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { BackendApiService } from '../../core/services/backend-api.service';
import { LanguageService } from '../../core/services/language.service';

@Component({selector:'app-api-gateway',standalone:true,imports:[CommonModule],templateUrl:'./api-gateway.component.html',styleUrls:['./api-gateway.component.scss']})
export class ApiGatewayComponent {
  private api=inject(BackendApiService); lang=inject(LanguageService);
  data:any={services:[],counters:{},policies:{}}; loading=false; message='';
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true;this.api.get<any>('/gateway/overview').subscribe({next:v=>{this.data=v;this.loading=false;},error:e=>{this.message=e?.error?.detail||'خطا در دریافت وضعیت Gateway';this.loading=false;}})}
  test(){this.api.post<any>('/gateway/test',{}).subscribe({next:v=>this.message=`Gateway OK · ${v.remaining_per_minute} درخواست باقی مانده`,error:e=>this.message=e?.error?.detail||'آزمون Gateway ناموفق بود'});}
  reset(service:string){this.api.post<any>(`/gateway/services/${service}/circuit/reset`,{}).subscribe({next:()=>{this.message='مدار سرویس بازنشانی شد';this.refresh()},error:e=>this.message=e?.error?.detail||'بازنشانی ناموفق بود'});}
}
