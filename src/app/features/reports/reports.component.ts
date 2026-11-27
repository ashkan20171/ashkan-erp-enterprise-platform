import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { ReportsService } from './reports.service';

@Component({selector:'ash-reports',standalone:true,imports:[CommonModule,RouterLink,RouterLinkActive,ActionModalComponent],templateUrl:'./reports.component.html',styleUrls:['./reports.component.scss']})
export class ReportsComponent {
  modal=false;
  create(v:{title:string;code:string;description:string}){this.modal=false;}
  readonly data=inject(ReportsService);
  readonly sections=[
    {label:'نمای کلی',icon:'◈',route:'/reports'},
    {label:'گزارش‌های فروش',icon:'↗',route:'/reports/sales'},
    {label:'گزارش‌های مالی',icon:'◌',route:'/reports/finance'},
    {label:'گزارش‌های انبار',icon:'▦',route:'/reports/inventory'},
    {label:'گزارش‌های منابع انسانی',icon:'♙',route:'/reports/hr'},
    {label:'گزارش‌های پروژه',icon:'◈',route:'/reports/projects'}
  ];
  money(v:number){return new Intl.NumberFormat('fa-IR').format(v);}
}
