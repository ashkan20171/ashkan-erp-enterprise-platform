import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { BackendApiService } from '../../core/services/backend-api.service';
import { LanguageService } from '../../core/services/language.service';

@Component({selector:'app-event-bus',standalone:true,imports:[CommonModule],templateUrl:'./event-bus.component.html',styleUrls:['./event-bus.component.scss']})
export class EventBusComponent {
  private api=inject(BackendApiService); lang=inject(LanguageService);
  data:any={}; events:any[]=[]; loading=false; message='';
  ngOnInit(){this.refresh();}
  refresh(){this.loading=true; this.api.get<any>('/event-bus/overview').subscribe({next:v=>{this.data=v;this.api.get<any[]>('/event-bus/outbox').subscribe({next:e=>this.events=e,error:()=>this.events=[]});this.loading=false;},error:e=>{this.message=e?.error?.detail||'خطا در دریافت وضعیت Event Bus';this.loading=false;}})}
  dispatch(){this.api.post<any>('/event-bus/dispatch',{}).subscribe({next:v=>{this.message=`${v.published} رویداد منتشر شد`;this.refresh()},error:e=>this.message=e?.error?.detail||'انتشار رویدادها ناموفق بود'});}
}
