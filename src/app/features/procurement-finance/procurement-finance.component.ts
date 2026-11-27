import {Component,inject} from '@angular/core';
import {CommonModule,CurrencyPipe} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {ProcurementFinanceService,PurchaseOrder,Invoice,Payment} from './procurement-finance.service';
import {MasterDataService,Product} from '../master-data/master-data.service';
@Component({selector:'ash-procurement-finance',standalone:true,imports:[CommonModule,FormsModule,CurrencyPipe],templateUrl:'./procurement-finance.component.html',styleUrls:['./procurement-finance.component.scss']})
export class ProcurementFinanceComponent {
 readonly api=inject(ProcurementFinanceService); readonly master=inject(MasterDataService);
 summary:any={purchase_orders:0,goods_receipts:0,purchase_invoices:0,supplier_payments:0,accounts_payable:0,inventory_receipts:0,journal_entries:0}; orders:PurchaseOrder[]=[]; invoices:Invoice[]=[]; payments:Payment[]=[]; products:Product[]=[]; tab:'orders'|'invoices'|'payments'|'journal'='orders'; error='';success='';loading=true;
 order={supplier_id:1,product_id:0,quantity:1,unit_price:0}; receipt={purchase_order_id:0,product_id:0,quantity:1}; invoiceOrder=0; payment={invoice_id:0,amount:0,method:'bank',reference:''};
 ngOnInit(){this.refresh();this.master.products().subscribe(x=>this.products=x)}
 refresh(){this.loading=true;this.api.summary().subscribe({next:x=>this.summary=x,error:e=>this.error=e?.error?.detail||'Backend در دسترس نیست.'});this.api.orders().subscribe(x=>this.orders=x);this.api.invoices().subscribe(x=>this.invoices=x);this.api.payments().subscribe({next:x=>{this.payments=x;this.loading=false},error:()=>this.loading=false})}
 createOrder(){this.resetMsg();if(!this.order.supplier_id||!this.order.product_id||this.order.quantity<1){this.error='تأمین‌کننده، کالا و تعداد را انتخاب کنید.';return}this.api.createOrder({supplier_id:this.order.supplier_id,items:[{product_id:this.order.product_id,quantity:this.order.quantity,unit_price:this.order.unit_price||undefined}]}).subscribe({next:()=>{this.success='سفارش خرید واقعی ثبت شد.';this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت سفارش خرید انجام نشد.'})}
 receive(){this.resetMsg();if(!this.receipt.purchase_order_id||!this.receipt.product_id||this.receipt.quantity<1){this.error='سفارش، کالا و مقدار دریافت را وارد کنید.';return}this.api.receive(this.receipt).subscribe({next:()=>{this.success='رسید کالا ثبت و موجودی افزایش یافت.';this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت رسید انجام نشد.'})}
 createInvoice(){this.resetMsg();if(!this.invoiceOrder){this.error='سفارش خرید را انتخاب کنید.';return}this.api.createInvoice({purchase_order_id:this.invoiceOrder}).subscribe({next:()=>{this.success='فاکتور خرید ثبت و سند حسابداری ایجاد شد.';this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت فاکتور انجام نشد.'})}
 pay(){this.resetMsg();if(!this.payment.invoice_id||this.payment.amount<=0){this.error='فاکتور و مبلغ پرداخت را وارد کنید.';return}this.api.pay(this.payment).subscribe({next:()=>{this.success='پرداخت ثبت و سند پرداخت ایجاد شد.';this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت پرداخت انجام نشد.'})}
 resetMsg(){this.error='';this.success=''}
 outstanding(i:Invoice){return Math.max(0,i.total-i.paid)}
}
