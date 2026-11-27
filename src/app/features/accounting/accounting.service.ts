import { Injectable } from '@angular/core';

export interface Account { code: string; name: string; type: string; balance: number; status: 'active' | 'inactive'; }
export interface JournalEntry { no: string; date: string; description: string; debit: number; credit: number; status: 'posted' | 'draft' | 'approved'; }
export interface Receivable { customer: string; invoice: string; dueDate: string; amount: number; paid: number; status: 'current' | 'overdue' | 'paid'; }
export interface Payable { supplier: string; invoice: string; dueDate: string; amount: number; paid: number; status: 'current' | 'overdue' | 'paid'; }
export interface BankAccount { name: string; bank: string; balance: number; currency: string; lastMovement: string; }

@Injectable({ providedIn: 'root' })
export class AccountingService {
  readonly accounts: Account[] = [
    { code: '1101', name: 'صندوق', type: 'دارایی جاری', balance: 185000000, status: 'active' },
    { code: '1102', name: 'بانک ملت - حساب جاری', type: 'دارایی جاری', balance: 1245000000, status: 'active' },
    { code: '1201', name: 'حساب‌های دریافتنی', type: 'دارایی جاری', balance: 870000000, status: 'active' },
    { code: '1301', name: 'موجودی کالا', type: 'دارایی جاری', balance: 2340000000, status: 'active' },
    { code: '2101', name: 'حساب‌های پرداختنی', type: 'بدهی جاری', balance: 640000000, status: 'active' },
    { code: '3101', name: 'سرمایه', type: 'حقوق مالکانه', balance: 3500000000, status: 'active' },
    { code: '4101', name: 'فروش محصولات', type: 'درآمد', balance: 4860000000, status: 'active' },
    { code: '5101', name: 'بهای تمام‌شده کالای فروش‌رفته', type: 'هزینه', balance: 2790000000, status: 'active' }
  ];

  readonly journalEntries: JournalEntry[] = [
    { no: 'JE-1405-00421', date: '1405/09/05', description: 'ثبت فاکتور فروش مشتری پارس‌گستر', debit: 185000000, credit: 185000000, status: 'posted' },
    { no: 'JE-1405-00420', date: '1405/09/05', description: 'ثبت پرداخت به تأمین‌کننده آریا', debit: 92000000, credit: 92000000, status: 'approved' },
    { no: 'JE-1405-00419', date: '1405/09/04', description: 'رسید انبار و شناسایی موجودی کالا', debit: 315000000, credit: 315000000, status: 'posted' },
    { no: 'JE-1405-00418', date: '1405/09/03', description: 'انتقال وجه بین حساب‌های بانکی', debit: 500000000, credit: 500000000, status: 'draft' }
  ];

  readonly receivables: Receivable[] = [
    { customer: 'شرکت پارس‌گستر', invoice: 'SI-1405-01842', dueDate: '1405/09/12', amount: 185000000, paid: 85000000, status: 'current' },
    { customer: 'فناوری نوین شرق', invoice: 'SI-1405-01795', dueDate: '1405/08/28', amount: 264000000, paid: 0, status: 'overdue' },
    { customer: 'بازرگانی سپهر', invoice: 'SI-1405-01771', dueDate: '1405/09/18', amount: 421000000, paid: 421000000, status: 'paid' }
  ];

  readonly payables: Payable[] = [
    { supplier: 'تأمین‌گستر آریا', invoice: 'PI-1405-00981', dueDate: '1405/09/10', amount: 176000000, paid: 84000000, status: 'current' },
    { supplier: 'پارس‌تجهیز', invoice: 'PI-1405-00952', dueDate: '1405/08/25', amount: 238000000, paid: 0, status: 'overdue' },
    { supplier: 'داده‌پردازان شرق', invoice: 'PI-1405-00933', dueDate: '1405/09/06', amount: 226000000, paid: 226000000, status: 'paid' }
  ];

  readonly bankAccounts: BankAccount[] = [
    { name: 'حساب جاری ۱۲۳۴', bank: 'بانک ملت', balance: 1245000000, currency: 'IRR', lastMovement: 'امروز، 09:42' },
    { name: 'حساب شرکت ۸۸۱۱', bank: 'بانک سامان', balance: 680000000, currency: 'IRR', lastMovement: 'دیروز، 16:10' },
    { name: 'حساب ارزی', bank: 'بانک سامان', balance: 18200, currency: 'USD', lastMovement: '1405/09/04' }
  ];

  readonly monthlyFlow = [
    { month: 'خرداد', income: 620, expense: 410 }, { month: 'تیر', income: 710, expense: 460 },
    { month: 'مرداد', income: 680, expense: 490 }, { month: 'شهریور', income: 790, expense: 520 },
    { month: 'مهر', income: 860, expense: 570 }, { month: 'آبان', income: 920, expense: 610 },
    { month: 'آذر', income: 980, expense: 650 }
  ];

  totalReceivables(): number { return this.receivables.reduce((sum, x) => sum + x.amount - x.paid, 0); }
  totalPayables(): number { return this.payables.reduce((sum, x) => sum + x.amount - x.paid, 0); }
  totalCash(): number { return this.bankAccounts.filter(x => x.currency === 'IRR').reduce((sum, x) => sum + x.balance, 185000000); }
}
