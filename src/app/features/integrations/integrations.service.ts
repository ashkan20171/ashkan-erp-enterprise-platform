import { Injectable, signal } from '@angular/core';

export type IntegrationStatus = 'متصل'|'نیازمند تنظیم'|'غیرفعال';
export type AutomationStatus = 'فعال'|'متوقف';
export type RunStatus = 'موفق'|'در انتظار تأیید'|'خطا';

export interface Integration { id:string; name:string; type:string; status:IntegrationStatus; description:string; lastSync:string; }
export interface AutomationRule { id:string; name:string; trigger:string; action:string; module:string; status:AutomationStatus; runs:number; requiresApproval:boolean; }
export interface AutomationRun { id:string; rule:string; time:string; status:RunStatus; detail:string; }

@Injectable({providedIn:'root'})
export class IntegrationsService {
  readonly integrations=signal<Integration[]>([
    {id:'int-1',name:'درگاه پرداخت',type:'Payment Gateway',status:'متصل',description:'دریافت وضعیت پرداخت و تطبیق تراکنش‌ها',lastSync:'۲ دقیقه قبل'},
    {id:'int-2',name:'ایمیل سازمانی',type:'SMTP',status:'متصل',description:'ارسال گزارش، اعلان و گردش کار',lastSync:'۵ دقیقه قبل'},
    {id:'int-3',name:'سامانه پیامک',type:'SMS',status:'نیازمند تنظیم',description:'ارسال اعلان‌های عملیاتی و یادآوری وصول',lastSync:'—'},
    {id:'int-4',name:'OpenAI / AI Gateway',type:'AI Provider',status:'نیازمند تنظیم',description:'تحلیل زبانی، خلاصه‌سازی و تصمیم‌یار هوشمند',lastSync:'—'},
    {id:'int-5',name:'ذخیره‌سازی سازمانی',type:'Storage',status:'غیرفعال',description:'پشتیبان‌گیری و نگهداری اسناد',lastSync:'—'}
  ]);
  readonly rules=signal<AutomationRule[]>([
    {id:'r-1',name:'هشدار کمبود موجودی',trigger:'موجودی کمتر از نقطه سفارش',action:'ایجاد درخواست خرید + اعلان مدیر خرید',module:'انبار',status:'فعال',runs:18,requiresApproval:true},
    {id:'r-2',name:'پیگیری مطالبات سررسیدشده',trigger:'سررسید فاکتور + ۳ روز',action:'ایجاد Task وصول + ارسال پیامک',module:'حسابداری',status:'فعال',runs:31,requiresApproval:false},
    {id:'r-3',name:'ریسک پروژه',trigger:'عقب‌ماندگی بیشتر از ۱۵٪',action:'اعلان مدیر پروژه + ایجاد اقدام اصلاحی',module:'پروژه‌ها',status:'فعال',runs:7,requiresApproval:true},
    {id:'r-4',name:'گزارش مدیریتی روزانه',trigger:'هر روز ساعت ۰۸:۰۰',action:'تولید خلاصه KPI و ارسال ایمیل',module:'گزارش‌ها',status:'فعال',runs:42,requiresApproval:false}
  ]);
  readonly runs=signal<AutomationRun[]>([
    {id:'run-1',rule:'گزارش مدیریتی روزانه',time:'امروز ۰۸:۰۰',status:'موفق',detail:'گزارش KPI با موفقیت تولید و ارسال شد.'},
    {id:'run-2',rule:'هشدار کمبود موجودی',time:'امروز ۰۷:۴۲',status:'در انتظار تأیید',detail:'درخواست خرید ۳ قلم بحرانی منتظر تأیید مدیر خرید است.'},
    {id:'run-3',rule:'پیگیری مطالبات سررسیدشده',time:'دیروز ۱۶:۳۰',status:'موفق',detail:'۵ Task وصول ایجاد شد.'}
  ]);

  toggleRule(id:string){this.rules.update(list=>list.map(x=>x.id===id?{...x,status:x.status==='فعال'?'متوقف':'فعال'}:x));}
  testRule(rule:AutomationRule){
    const status:RunStatus=rule.requiresApproval?'در انتظار تأیید':'موفق';
    this.runs.update(list=>[{id:`run-${Date.now()}`,rule:rule.name,time:'همین حالا',status,detail:rule.requiresApproval?'اجرای آزمایشی ایجاد شد و برای تأیید انسانی صف‌بندی شد.':'اجرای آزمایشی با موفقیت انجام شد.'},...list]);
    this.rules.update(list=>list.map(x=>x.id===rule.id?{...x,runs:x.runs+1}:x));
  }
  sync(id:string){this.integrations.update(list=>list.map(x=>x.id===id?{...x,status:'متصل',lastSync:'همین حالا'}:x));}
  connectedCount(){return this.integrations().filter(x=>x.status==='متصل').length;}
  activeRules(){return this.rules().filter(x=>x.status==='فعال').length;}
  pendingRuns(){return this.runs().filter(x=>x.status==='در انتظار تأیید').length;}
}
