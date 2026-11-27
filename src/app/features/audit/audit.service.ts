import { Injectable, signal } from '@angular/core';

export type AuditLevel = 'اطلاعات' | 'موفق' | 'هشدار';
export interface AuditEvent { id:string; time:string; actor:string; action:string; module:string; level:AuditLevel; detail:string; }
export interface AppNotification { id:string; title:string; message:string; time:string; read:boolean; type:'info'|'success'|'warning'; }

@Injectable({providedIn:'root'})
export class AuditService {
  readonly events = signal<AuditEvent[]>([
    {id:'a-1001',time:new Date().toISOString(),actor:'Ashkan Admin',action:'ورود به سامانه',module:'امنیت',level:'موفق',detail:'ورود موفق به پنل مدیریت'},
    {id:'a-1002',time:new Date(Date.now()-18*60000).toISOString(),actor:'ERP Manager',action:'ایجاد سفارش خرید',module:'خرید',level:'موفق',detail:'سفارش PO-2048 ایجاد شد'},
    {id:'a-1003',time:new Date(Date.now()-42*60000).toISOString(),actor:'Operations User',action:'ثبت اصلاح موجودی',module:'انبار',level:'هشدار',detail:'اصلاح موجودی برای انبار مرکزی نیازمند بررسی است'},
    {id:'a-1004',time:new Date(Date.now()-2*3600000).toISOString(),actor:'Ashkan Admin',action:'تغییر رمز عبور',module:'کاربران',level:'اطلاعات',detail:'رمز عبور یک کاربر توسط Administrator تغییر کرد'}
  ]);
  readonly notifications = signal<AppNotification[]>([
    {id:'n-1',title:'تأییدیه جدید',message:'یک درخواست خرید در انتظار تأیید شماست.',time:'۵ دقیقه قبل',read:false,type:'warning'},
    {id:'n-2',title:'گزارش آماده شد',message:'گزارش عملکرد فروش ماه جاری آماده مشاهده است.',time:'۲۵ دقیقه قبل',read:false,type:'success'},
    {id:'n-3',title:'ورود موفق',message:'آخرین ورود شما با موفقیت ثبت شد.',time:'۱ ساعت قبل',read:true,type:'info'}
  ]);
  add(event:Omit<AuditEvent,'id'|'time'>){ this.events.update(list=>[{...event,id:`a-${Date.now()}`,time:new Date().toISOString()},...list]); }
  unreadCount(){ return this.notifications().filter(n=>!n.read).length; }
  markRead(id:string){ this.notifications.update(list=>list.map(n=>n.id===id?{...n,read:true}:n)); }
  markAllRead(){ this.notifications.update(list=>list.map(n=>({...n,read:true}))); }
}
