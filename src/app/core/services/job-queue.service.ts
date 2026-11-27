import { Injectable, signal } from '@angular/core';

export type JobStatus = 'queued'|'running'|'completed'|'failed';
export interface BackgroundJob { id:string; name:string; queue:string; status:JobStatus; progress:number; startedAt?:string; finishedAt?:string; detail:string; }

@Injectable({providedIn:'root'})
export class JobQueueService {
  readonly jobs = signal<BackgroundJob[]>([
    {id:'job-501',name:'تولید گزارش فروش ماهانه',queue:'reports',status:'completed',progress:100,startedAt:new Date(Date.now()-48*60000).toISOString(),finishedAt:new Date(Date.now()-44*60000).toISOString(),detail:'گزارش آماده مشاهده است.'},
    {id:'job-502',name:'تحلیل هوشمند موجودی',queue:'ai',status:'running',progress:72,startedAt:new Date(Date.now()-6*60000).toISOString(),detail:'در حال تحلیل گردش کالاها'},
    {id:'job-503',name:'همگام‌سازی مشتریان CRM',queue:'integrations',status:'queued',progress:0,detail:'منتظر آزاد شدن Worker'},
    {id:'job-504',name:'ارسال اعلان‌های سررسید',queue:'notifications',status:'failed',progress:35,detail:'اتصال سرویس پیامک در دسترس نیست.'}
  ]);

  enqueue(name:string, queue:string): void {
    this.jobs.update(items => [{id:`job-${Date.now()}`,name,queue,status:'queued',progress:0,detail:'در صف اجرا قرار گرفت.'},...items]);
  }
  retry(id:string): void {
    this.jobs.update(items => items.map(j => j.id===id ? {...j,status:'queued',progress:0,detail:'برای اجرای مجدد در صف قرار گرفت.'} : j));
  }
}
