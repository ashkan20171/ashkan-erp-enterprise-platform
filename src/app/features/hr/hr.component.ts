import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { HrService } from './hr.service';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';

@Component({selector:'ash-hr',standalone:true,imports:[CommonModule,RouterLink,RouterLinkActive,ActionModalComponent],templateUrl:'./hr.component.html',styleUrls:['./hr.component.scss']})
export class HrComponent {
  readonly hr=inject(HrService);
  readonly route=inject(ActivatedRoute);
  section(){return this.route.snapshot.paramMap.get('section') ?? 'dashboard';}
  sectionTitle(){const map:Record<string,string>={chart:'سرفصل حساب‌ها', 'chart-of-accounts':'سرفصل حساب‌ها','journal-entries':'اسناد حسابداری','general-ledger':'دفتر کل',receivables:'دریافتنی‌ها',payables:'پرداختنی‌ها','cash-bank':'صندوق و بانک',reports:'گزارش‌های مالی',employees:'پرسنل',departments:'واحدها و سمت‌ها',contracts:'قراردادها',attendance:'حضور و غیاب',leaves:'مرخصی و مأموریت',payroll:'حقوق و دستمزد','hr-reports':'گزارش‌های HR',products:'کالاها',warehouses:'انبارها',receipts:'رسید ورود',issues:'حواله خروج',adjustments:'اصلاح موجودی',stock:'موجودی کالاها',movements:'گردش‌های انبار',transfers:'انتقال بین انبارها',list:'پروژه‌ها',tasks:'وظایف و فعالیت‌ها',resources:'منابع و هزینه‌ها',assets:'دارایی‌ها','project-reports':'گزارش‌های پروژه'};return map[this.section()] ?? this.section();}
  modal=false; action='عملیات منابع انسانی';
  openAction(action:string){this.action=action;this.modal=true;}
  closeAction(){this.modal=false;}
  createAction(){this.modal=false;}
  readonly sections=[
    {label:'داشبورد منابع انسانی',icon:'◈',route:'/hr'},
    {label:'پرسنل',icon:'♙',route:'/hr/employees'},
    {label:'واحدها و سمت‌ها',icon:'▤',route:'/hr/departments'},
    {label:'قراردادها',icon:'▥',route:'/hr/contracts'},
    {label:'حضور و غیاب',icon:'◷',route:'/hr/attendance'},
    {label:'مرخصی و مأموریت',icon:'↗',route:'/hr/leaves'},
    {label:'حقوق و دستمزد',icon:'₿',route:'/hr/payroll'},
    {label:'گزارش‌های HR',icon:'▦',route:'/hr/reports'}
  ];
  money(v:number){return new Intl.NumberFormat('fa-IR').format(v);}
  bar(v:number){return Math.max(18,Math.round(v/1.5));}
}
