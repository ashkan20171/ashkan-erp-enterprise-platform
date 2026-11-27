import { Injectable } from '@angular/core';

export interface Employee { id:number; code:string; name:string; role:string; department:string; status:'فعال'|'مرخصی'|'غیرفعال'; salary:number; joinDate:string; avatar:string; }
export interface Leave { employee:string; type:string; from:string; to:string; days:number; status:'تأیید شده'|'در انتظار'|'رد شده'; }
export interface Payroll { month:string; employees:number; gross:number; deductions:number; net:number; status:string; }

@Injectable({providedIn:'root'})
export class HrService {
  employees:Employee[]=[
    {id:1,code:'EMP-1001',name:'سارا احمدی',role:'مدیر منابع انسانی',department:'منابع انسانی',status:'فعال',salary:420000000,joinDate:'1401/02/18',avatar:'SA'},
    {id:2,code:'EMP-1008',name:'علی رضایی',role:'کارشناس فروش',department:'فروش',status:'فعال',salary:280000000,joinDate:'1402/06/11',avatar:'AR'},
    {id:3,code:'EMP-1014',name:'نگار کریمی',role:'حسابدار ارشد',department:'مالی',status:'مرخصی',salary:350000000,joinDate:'1400/09/04',avatar:'NK'},
    {id:4,code:'EMP-1022',name:'محمد موسوی',role:'کارشناس انبار',department:'عملیات',status:'فعال',salary:245000000,joinDate:'1403/01/22',avatar:'MM'},
    {id:5,code:'EMP-1031',name:'پریسا مرادی',role:'کارشناس منابع انسانی',department:'منابع انسانی',status:'فعال',salary:265000000,joinDate:'1403/05/08',avatar:'PM'}
  ];
  leaves:Leave[]=[
    {employee:'نگار کریمی',type:'استحقاقی',from:'1405/09/10',to:'1405/09/12',days:3,status:'تأیید شده'},
    {employee:'علی رضایی',type:'استحقاقی',from:'1405/09/18',to:'1405/09/19',days:2,status:'در انتظار'},
    {employee:'محمد موسوی',type:'ساعتی',from:'1405/09/21',to:'1405/09/21',days:1,status:'در انتظار'}
  ];
  payroll:Payroll[]=[
    {month:'آذر ۱۴۰۵',employees:128,gross:45800000000,deductions:6200000000,net:39600000000,status:'در حال پردازش'},
    {month:'آبان ۱۴۰۵',employees:126,gross:44900000000,deductions:6080000000,net:38820000000,status:'پرداخت شده'},
    {month:'مهر ۱۴۰۵',employees:124,gross:43800000000,deductions:5940000000,net:37860000000,status:'پرداخت شده'}
  ];
  departments=[{name:'فروش',count:34},{name:'عملیات',count:41},{name:'مالی',count:18},{name:'منابع انسانی',count:12},{name:'فناوری اطلاعات',count:23}];
  totalEmployees(){return 128;} activeEmployees(){return 121;} onLeave(){return 7;} monthlyPayroll(){return 39600000000;}
}
