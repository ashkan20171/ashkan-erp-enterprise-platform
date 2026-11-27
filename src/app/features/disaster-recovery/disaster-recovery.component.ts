import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BackendApiService } from '../../core/services/backend-api.service';
import { LanguageService } from '../../core/services/language.service';

@Component({selector:'app-disaster-recovery',standalone:true,imports:[CommonModule],templateUrl:'./disaster-recovery.component.html',styleUrls:['./disaster-recovery.component.scss']})
export class DisasterRecoveryComponent {
  private api=inject(BackendApiService);
  lang=inject(LanguageService);
  data:any={backups:[]}; busy=false; message='';
  ngOnInit(){this.load();}
  load(){this.api.get<any>('/api/v1/backup/overview').subscribe({next:x=>this.data=x,error:e=>this.message=e?.error?.detail||'خطا در دریافت اطلاعات پشتیبان'});}
  create(){this.busy=true;this.message='';this.api.post<any>('/api/v1/backup/create',{}).subscribe({next:x=>{this.message='پشتیبان با موفقیت ایجاد شد';this.busy=false;this.load()},error:e=>{this.message=e?.error?.detail||'ایجاد پشتیبان ناموفق بود';this.busy=false}})}
  cleanup(){this.api.post<any>('/api/v1/backup/cleanup',{}).subscribe({next:x=>{this.message=`${x.removed?.length||0} فایل قدیمی حذف شد`;this.load()},error:e=>this.message=e?.error?.detail||'پاکسازی ناموفق بود'})}
}
