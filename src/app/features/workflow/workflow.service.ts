import { Injectable, signal } from '@angular/core';
export interface ApprovalItem { id:string; title:string; module:string; requester:string; amount:string; status:'در انتظار'|'تأیید شده'|'رد شده'; date:string; priority:'بالا'|'متوسط'|'کم'; }
@Injectable({providedIn:'root'})
export class WorkflowService {
  readonly items = signal<ApprovalItem[]>([
    {id:'APR-1048',title:'سفارش خرید تجهیزات شبکه',module:'خرید',requester:'سارا احمدی',amount:'۸۶۰M',status:'در انتظار',date:'امروز 09:20',priority:'بالا'},
    {id:'APR-1047',title:'پرداخت فاکتور تأمین‌کننده',module:'مالی',requester:'محمد رضایی',amount:'۴۲۰M',status:'در انتظار',date:'امروز 10:05',priority:'متوسط'},
    {id:'APR-1046',title:'مرخصی کارشناس فروش',module:'منابع انسانی',requester:'نگار کریمی',amount:'—',status:'تأیید شده',date:'دیروز 16:30',priority:'کم'},
    {id:'APR-1045',title:'تعدیل موجودی انبار مرکزی',module:'انبار',requester:'علی موسوی',amount:'—',status:'رد شده',date:'دیروز 14:15',priority:'متوسط'}
  ]);
  add(title:string, code:string){this.items.update(v=>[{id:code||`APR-${Date.now().toString().slice(-4)}`,title,module:'گردش کار',requester:'کاربر جاری',amount:'—',status:'در انتظار',date:'همین الان',priority:'متوسط'},...v]);}
  approve(id:string){this.items.update(v=>v.map(x=>x.id===id?{...x,status:'تأیید شده'}:x));}
  reject(id:string){this.items.update(v=>v.map(x=>x.id===id?{...x,status:'رد شده'}:x));}
}
