import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { AccountingService } from './accounting.service';

@Component({
  selector: 'ash-accounting',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, ActionModalComponent],
  templateUrl: './accounting.component.html',
  styleUrls: ['./accounting.component.scss']
})
export class AccountingComponent {
  modal=false;
  action='عملیات حسابداری';
  openAction(action:string){this.action=action;this.modal=true;}
  closeAction(){this.modal=false;}
  createAction(){this.modal=false;}
  openJournal(){this.openAction('سند حسابداری جدید');}
  closeJournal(){this.closeAction();}
  createJournal(){this.closeAction();}
  readonly accounting = inject(AccountingService);
  readonly route=inject(ActivatedRoute);
  section(){return this.route.snapshot.paramMap.get('section') ?? 'dashboard';}
  sectionTitle(){const map:Record<string,string>={'chart-of-accounts':'سرفصل حساب‌ها','journal-entries':'اسناد حسابداری','general-ledger':'دفتر کل',receivables:'دریافتنی‌ها',payables:'پرداختنی‌ها','cash-bank':'صندوق و بانک',reports:'گزارش‌های مالی'};return map[this.section()] ?? this.section();}
  readonly sections = [
    { label: 'داشبورد مالی', icon: '◈', route: '/accounting' },
    { label: 'سرفصل حساب‌ها', icon: '▤', route: '/accounting/chart-of-accounts' },
    { label: 'اسناد حسابداری', icon: '▥', route: '/accounting/journal-entries' },
    { label: 'دفتر کل', icon: '▦', route: '/accounting/general-ledger' },
    { label: 'دریافتنی‌ها', icon: '↙', route: '/accounting/receivables' },
    { label: 'پرداختنی‌ها', icon: '↗', route: '/accounting/payables' },
    { label: 'صندوق و بانک', icon: '₿', route: '/accounting/cash-bank' },
    { label: 'گزارش‌های مالی', icon: '▥', route: '/accounting/reports' }
  ];

  money(value: number): string {
    return new Intl.NumberFormat('fa-IR').format(value);
  }

  barHeight(value: number): number { return Math.max(12, Math.round(value / 10)); }
}
