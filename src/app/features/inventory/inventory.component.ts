import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { CurrencyPipe } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { InventoryService } from './inventory.service';

@Component({
  selector:'ash-inventory', standalone:true, imports:[CurrencyPipe,RouterLink,ActionModalComponent],
  templateUrl:'./inventory.component.html', styleUrl:'./inventory.component.scss'
})
export class InventoryComponent {
  readonly inventory=inject(InventoryService);
  readonly route=inject(ActivatedRoute);
  section(){return this.route.snapshot.paramMap.get('section') ?? 'dashboard';}
  sectionTitle(){const map:Record<string,string>={chart:'سرفصل حساب‌ها', 'chart-of-accounts':'سرفصل حساب‌ها','journal-entries':'اسناد حسابداری','general-ledger':'دفتر کل',receivables:'دریافتنی‌ها',payables:'پرداختنی‌ها','cash-bank':'صندوق و بانک',reports:'گزارش‌های مالی',employees:'پرسنل',departments:'واحدها و سمت‌ها',contracts:'قراردادها',attendance:'حضور و غیاب',leaves:'مرخصی و مأموریت',payroll:'حقوق و دستمزد','hr-reports':'گزارش‌های HR',products:'کالاها',warehouses:'انبارها',receipts:'رسید ورود',issues:'حواله خروج',adjustments:'اصلاح موجودی',stock:'موجودی کالاها',movements:'گردش‌های انبار',transfers:'انتقال بین انبارها',list:'پروژه‌ها',tasks:'وظایف و فعالیت‌ها',resources:'منابع و هزینه‌ها',assets:'دارایی‌ها','project-reports':'گزارش‌های پروژه'};return map[this.section()] ?? this.section();}
  modal=false;
  action='عملیات انبار';
  openAction(action:string){this.action=action;this.modal=true;}
  closeAction(){this.modal=false;}
  createAction(){this.modal=false;}
  statusLabel(status:string){return ({healthy:'موجودی مناسب',low:'موجودی کم',out:'ناموجود'} as Record<string,string>)[status]??status;}
  movementLabel(type:string){return ({receipt:'ورود کالا',issue:'خروج کالا',transfer:'انتقال',adjustment:'اصلاح موجودی'} as Record<string,string>)[type]??type;}
  available(onHand:number,reserved:number){return onHand-reserved;}
}
