import { Injectable, signal, computed } from '@angular/core';

export interface Project { id:string; code:string; name:string; customer:string; manager:string; status:'فعال'|'در حال بررسی'|'تکمیل شده'|'متوقف'; progress:number; budget:number; spent:number; start:string; due:string; tasks:number; completedTasks:number; }
export interface Task { id:string; title:string; project:string; assignee:string; priority:'بالا'|'متوسط'|'کم'; status:'انجام نشده'|'در حال انجام'|'انجام شده'; due:string; }
export interface Asset { id:string; code:string; name:string; category:string; location:string; owner:string; value:number; status:'فعال'|'تعمیر'|'بازنشسته'; }

@Injectable({providedIn:'root'})
export class ProjectsService {
  readonly projects:Project[]=[
    {id:'p1',code:'PRJ-1405-021',name:'پیاده‌سازی ERP سازمانی',customer:'شرکت آریا',manager:'مریم احمدی',status:'فعال',progress:72,budget:4800000000,spent:3260000000,start:'۱۴۰۵/۰۷/۰۱',due:'۱۴۰۵/۱۲/۲۰',tasks:42,completedTasks:30},
    {id:'p2',code:'PRJ-1405-018',name:'پرتال مشتریان',customer:'گروه پارس',manager:'علی رضایی',status:'در حال بررسی',progress:38,budget:1850000000,spent:690000000,start:'۱۴۰۵/۰۸/۱۵',due:'۱۴۰۶/۰۲/۱۰',tasks:26,completedTasks:10},
    {id:'p3',code:'PRJ-1405-011',name:'ارتقای زیرساخت شبکه',customer:'شرکت آریا',manager:'سینا کریمی',status:'تکمیل شده',progress:100,budget:920000000,spent:884000000,start:'۱۴۰۵/۰۴/۱۰',due:'۱۴۰۵/۰۸/۳۰',tasks:18,completedTasks:18},
    {id:'p4',code:'PRJ-1405-024',name:'هوشمندسازی انبار',customer:'صنایع نوین',manager:'نگار موسوی',status:'فعال',progress:56,budget:2650000000,spent:1210000000,start:'۱۴۰۵/۰۹/۰۱',due:'۱۴۰۶/۰۳/۱۵',tasks:34,completedTasks:19}
  ];
  readonly tasks:Task[]=[
    {id:'T-104',title:'طراحی گردش تأیید فاکتور',project:'پیاده‌سازی ERP سازمانی',assignee:'مریم احمدی',priority:'بالا',status:'در حال انجام',due:'۱۴۰۵/۱۰/۰۸'},
    {id:'T-118',title:'اتصال سرویس احراز هویت',project:'پرتال مشتریان',assignee:'علی رضایی',priority:'بالا',status:'انجام نشده',due:'۱۴۰۵/۱۰/۱۲'},
    {id:'T-096',title:'تحویل مستندات شبکه',project:'ارتقای زیرساخت شبکه',assignee:'سینا کریمی',priority:'کم',status:'انجام شده',due:'۱۴۰۵/۰۸/۲۸'},
    {id:'T-127',title:'تعریف محل‌های جدید انبار',project:'هوشمندسازی انبار',assignee:'نگار موسوی',priority:'متوسط',status:'در حال انجام',due:'۱۴۰۵/۱۰/۱۵'}
  ];
  readonly assets:Asset[]=[
    {id:'a1',code:'AST-00128',name:'سرور Dell PowerEdge',category:'زیرساخت',location:'اتاق سرور مرکزی',owner:'IT',value:1850000000,status:'فعال'},
    {id:'a2',code:'AST-00214',name:'لیفتراک برقی',category:'تجهیزات انبار',location:'انبار مرکزی',owner:'عملیات',value:1240000000,status:'فعال'},
    {id:'a3',code:'AST-00177',name:'سیستم تهویه صنعتی',category:'تأسیسات',location:'کارخانه',owner:'تأسیسات',value:680000000,status:'تعمیر'},
    {id:'a4',code:'AST-00094',name:'خودروی سازمانی',category:'خودرو',location:'پارکینگ مرکزی',owner:'اداری',value:2140000000,status:'فعال'}
  ];
  readonly totalBudget=computed(()=>this.projects.reduce((s,p)=>s+p.budget,0));
  readonly totalSpent=computed(()=>this.projects.reduce((s,p)=>s+p.spent,0));
  readonly activeProjects=computed(()=>this.projects.filter(p=>p.status==='فعال').length);
  readonly totalTasks=computed(()=>this.projects.reduce((s,p)=>s+p.tasks,0));
  readonly completedTasks=computed(()=>this.projects.reduce((s,p)=>s+p.completedTasks,0));
  readonly assetValue=computed(()=>this.assets.reduce((s,a)=>s+a.value,0));
}
