import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { ProjectsService, Project } from './projects.service';

@Component({selector:'ash-projects',standalone:true,imports:[CommonModule,RouterLink,RouterLinkActive,ActionModalComponent],templateUrl:'./projects.component.html',styleUrls:['./projects.component.scss']})
export class ProjectsComponent {
  readonly data=inject(ProjectsService);
  readonly route=inject(ActivatedRoute);
  section(){return this.route.snapshot.paramMap.get('section') ?? 'dashboard';}
  sectionTitle(){const map:Record<string,string>={chart:'سرفصل حساب‌ها', 'chart-of-accounts':'سرفصل حساب‌ها','journal-entries':'اسناد حسابداری','general-ledger':'دفتر کل',receivables:'دریافتنی‌ها',payables:'پرداختنی‌ها','cash-bank':'صندوق و بانک',reports:'گزارش‌های مالی',employees:'پرسنل',departments:'واحدها و سمت‌ها',contracts:'قراردادها',attendance:'حضور و غیاب',leaves:'مرخصی و مأموریت',payroll:'حقوق و دستمزد','hr-reports':'گزارش‌های HR',products:'کالاها',warehouses:'انبارها',receipts:'رسید ورود',issues:'حواله خروج',adjustments:'اصلاح موجودی',stock:'موجودی کالاها',movements:'گردش‌های انبار',transfers:'انتقال بین انبارها',list:'پروژه‌ها',tasks:'وظایف و فعالیت‌ها',resources:'منابع و هزینه‌ها',assets:'دارایی‌ها','project-reports':'گزارش‌های پروژه'};return map[this.section()] ?? this.section();}
  modal=false; action='عملیات پروژه';
  openAction(action:string){this.action=action;this.modal=true;}
  closeAction(){this.modal=false;}
  createAction(){this.modal=false;}
  readonly sections=[
    {label:'داشبورد پروژه‌ها',icon:'◈',route:'/projects'},
    {label:'پروژه‌ها',icon:'▤',route:'/projects/list'},
    {label:'وظایف و فعالیت‌ها',icon:'✓',route:'/projects/tasks'},
    {label:'منابع و هزینه‌ها',icon:'₿',route:'/projects/resources'},
    {label:'دارایی‌ها',icon:'▦',route:'/projects/assets'},
    {label:'گزارش‌ها',icon:'▥',route:'/projects/reports'}
  ];
  money(v:number){return new Intl.NumberFormat('fa-IR').format(v);}
  budgetPercent(p:Project){return p.budget ? Math.min(100,Math.round(p.spent/p.budget*100)) : 0;}
}
