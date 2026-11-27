import { Injectable, computed, signal } from '@angular/core';

export interface ReportKpi { label:string; value:string; change:string; tone:'up'|'down'|'neutral'; icon:string; }
export interface ReportRow { id:string; title:string; module:string; owner:string; updated:string; status:'آماده'|'در حال تولید'|'زمان‌بندی شده'; type:string; }

@Injectable({providedIn:'root'})
export class ReportsService {
  readonly period = signal('این ماه');
  readonly kpis:ReportKpi[]=[
    {label:'درآمد فروش',value:'۱۲.۸ میلیارد',change:'+۱۸.۴٪',tone:'up',icon:'↗'},
    {label:'هزینه خرید',value:'۷.۴ میلیارد',change:'+۶.۱٪',tone:'neutral',icon:'◈'},
    {label:'سود عملیاتی',value:'۳.۹ میلیارد',change:'+۲۲.۷٪',tone:'up',icon:'◉'},
    {label:'وضعیت وصول',value:'۸۲٪',change:'+۴.۳٪',tone:'up',icon:'✓'}
  ];
  readonly reports:ReportRow[]=[
    {id:'R-001',title:'داشبورد عملکرد فروش',module:'فروش',owner:'مدیریت فروش',updated:'امروز، ۰۸:۴۵',status:'آماده',type:'داشبورد'},
    {id:'R-002',title:'گزارش سود و زیان',module:'حسابداری',owner:'واحد مالی',updated:'امروز، ۰۸:۱۰',status:'آماده',type:'مالی'},
    {id:'R-003',title:'تحلیل موجودی و گردش کالا',module:'انبار',owner:'مدیریت زنجیره تأمین',updated:'دیروز، ۱۷:۳۰',status:'آماده',type:'تحلیلی'},
    {id:'R-004',title:'گزارش عملکرد منابع انسانی',module:'منابع انسانی',owner:'مدیریت HR',updated:'دیروز، ۱۵:۲۰',status:'زمان‌بندی شده',type:'منابع انسانی'},
    {id:'R-005',title:'هزینه و پیشرفت پروژه‌ها',module:'پروژه‌ها',owner:'دفتر PMO',updated:'۱۴۰۵/۱۰/۰۶',status:'آماده',type:'پروژه'},
    {id:'R-006',title:'گزارش جریان نقدینگی',module:'حسابداری',owner:'خزانه‌داری',updated:'۱۴۰۵/۱۰/۰۶',status:'در حال تولید',type:'مالی'}
  ];
  readonly sales=[38,46,42,58,64,61,72,78,69,83,88,94];
  readonly modules=[
    {name:'فروش و CRM',value:86,icon:'◈'},
    {name:'حسابداری',value:78,icon:'◌'},
    {name:'انبار و خرید',value:71,icon:'▦'},
    {name:'منابع انسانی',value:64,icon:'♙'},
    {name:'پروژه‌ها',value:58,icon:'◈'}
  ];
  readonly readyCount=computed(()=>this.reports.filter(r=>r.status==='آماده').length);
}
