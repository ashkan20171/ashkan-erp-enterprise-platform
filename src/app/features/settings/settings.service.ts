import { Injectable } from '@angular/core';

export interface CompanySetting { key: string; label: string; value: string; category: string; }
export interface Integration { name: string; type: string; status: 'متصل'|'غیرفعال'|'نیازمند تنظیم'; description: string; }

@Injectable({providedIn:'root'})
export class SettingsService {
  private settings: CompanySetting[] = [
    {key:'companyName',label:'نام شرکت',value:'Ashkan Enterprise',category:'عمومی'},
    {key:'currency',label:'واحد پول',value:'ریال',category:'مالی'},
    {key:'fiscalYear',label:'سال مالی',value:'1405',category:'مالی'},
    {key:'timezone',label:'منطقه زمانی',value:'Asia/Tehran',category:'عمومی'},
    {key:'dateFormat',label:'قالب تاریخ',value:'1405/08/05',category:'عمومی'},
    {key:'invoicePrefix',label:'پیش‌شماره فاکتور',value:'INV-',category:'فروش'}
  ];
  private integrations: Integration[] = [
    {name:'درگاه پرداخت',type:'Payment Gateway',status:'متصل',description:'اتصال امن برای دریافت پرداخت‌های آنلاین'},
    {name:'سامانه پیامک',type:'SMS',status:'نیازمند تنظیم',description:'ارسال اعلان‌ها و پیام‌های عملیاتی'},
    {name:'ایمیل سازمانی',type:'SMTP',status:'متصل',description:'ارسال ایمیل‌های سیستمی و گزارش‌ها'},
    {name:'API حسابداری',type:'REST API',status:'غیرفعال',description:'اتصال به سرویس حسابداری خارجی'}
  ];
  getSettings(){ return this.settings; }
  getIntegrations(){ return this.integrations; }
}
