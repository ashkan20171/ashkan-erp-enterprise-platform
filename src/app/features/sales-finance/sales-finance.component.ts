import { Component, inject } from '@angular/core';
import { CommonModule, CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SalesFinanceService, SalesInvoice, CustomerPayment, SalesOrder } from './sales-finance.service';
@Component({selector:'ash-sales-finance',standalone:true,imports:[CommonModule,FormsModule,CurrencyPipe],templateUrl:'./sales-finance.component.html',styleUrls:['./sales-finance.component.scss']})
export class SalesFinanceComponent {
 readonly api=inject(SalesFinanceService); summary:any={sales_orders:0,sales_invoices:0,customer_payments:0,accounts_receivable:0,cash_collected:0,journal_entries:0}; orders:SalesOrder[]=[]; invoices:SalesInvoice[]=[]; payments:CustomerPayment[]=[]; tab:'invoices'|'payments'='invoices'; selectedOrder=0; selectedInvoice=0; payment={amount:0,method:'bank',reference:''}; error=''; success='';
 ngOnInit(){this.refresh()}
 refresh(){this.api.summary().subscribe(x=>this.summary=x);this.api.orders().subscribe(x=>this.orders=x);this.api.invoices().subscribe(x=>this.invoices=x);this.api.payments().subscribe(x=>this.payments=x)}
 invoice(){this.error='';if(!this.selectedOrder){this.error='یک سفارش فروش را انتخاب کنید.';return}this.api.createInvoice(this.selectedOrder).subscribe({next:()=>{this.success='فاکتور فروش ایجاد و سند دریافتنی ثبت شد.';this.selectedOrder=0;this.refresh()},error:e=>this.error=e?.error?.detail||'صدور فاکتور انجام نشد.'})}
 pay(){this.error='';if(!this.selectedInvoice||this.payment.amount<=0){this.error='فاکتور و مبلغ پرداخت را انتخاب کنید.';return}this.api.pay({invoice_id:this.selectedInvoice,amount:this.payment.amount,method:this.payment.method,reference:this.payment.reference||undefined}).subscribe({next:()=>{this.success='دریافت مشتری ثبت و سند حسابداری ایجاد شد.';this.selectedInvoice=0;this.payment={amount:0,method:'bank',reference:''};this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت دریافت انجام نشد.'})}
}
