import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({selector:'app-dr-intelligence',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./dr-intelligence.component.html',styleUrls:['./dr-intelligence.component.scss']})
export class DrIntelligenceComponent {
  overview:any={history:[],latest:null}; busy=false; message=''; windowHours=168;
  constructor(private api:BackendApiService){this.load();}
  load(){this.api.get<any>('/api/v1/dr-intelligence/overview').subscribe({next:x=>this.overview=x,error:e=>this.message=e?.error?.detail||'خطا در دریافت تحلیل بازیابی'});}
  analyze(){this.busy=true;this.message='';this.api.post<any>('/api/v1/dr-intelligence/analyze',{window_hours:this.windowHours}).subscribe({next:x=>{this.overview.latest=x;this.message='تحلیل پیش‌بینی بازیابی با موفقیت ثبت شد.';this.busy=false;this.load();},error:e=>{this.message=e?.error?.detail||'اجرای تحلیل ناموفق بود';this.busy=false;}});}
  percent(v:number){return `${Math.round((v||0)*100)}%`;}
  level(v:string){return ({low:'کم',medium:'متوسط',high:'زیاد',critical:'بحرانی'} as any)[v]||v;}
  date(v:string){return v?new Date(v+'Z').toLocaleString('fa-IR'): '—';}
}
