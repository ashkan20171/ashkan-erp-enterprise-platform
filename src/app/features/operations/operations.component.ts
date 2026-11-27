import { Component, inject } from '@angular/core';
import { CommonModule, CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { OperationsService, SalesOrder, StockMovement } from './operations.service';
import { MasterDataService, Customer, Product } from '../master-data/master-data.service';

@Component({selector:'ash-operations',standalone:true,imports:[CommonModule,FormsModule,CurrencyPipe],templateUrl:'./operations.component.html',styleUrls:['./operations.component.scss']})
export class OperationsComponent {
  readonly api=inject(OperationsService); readonly master=inject(MasterDataService);
  summary:any={customers:0,products:0,sales_orders:0,stock_movements:0,low_stock_products:0}; orders:SalesOrder[]=[]; movements:StockMovement[]=[]; customers:Customer[]=[]; products:Product[]=[];
  tab:'orders'|'stock'='orders'; loading=true; error=''; success='';
  order={customer_id:0,product_id:0,quantity:1,unit_price:0}; movement={product_id:0,movement_type:'receipt',quantity:1,note:''};
  ngOnInit(){this.refresh(); this.master.customers().subscribe(x=>this.customers=x); this.master.products().subscribe(x=>this.products=x);}
  refresh(){this.loading=true; this.api.summary().subscribe({next:x=>this.summary=x,error:()=>this.error='Backend در دسترس نیست.'}); this.api.orders().subscribe(x=>this.orders=x); this.api.movements().subscribe({next:x=>{this.movements=x;this.loading=false},error:()=>this.loading=false});}
  createOrder(){this.error=''; if(!this.order.customer_id||!this.order.product_id||this.order.quantity<1){this.error='مشتری، کالا و تعداد را انتخاب کنید.';return;} this.api.createOrder({customer_id:this.order.customer_id,items:[{product_id:this.order.product_id,quantity:this.order.quantity,unit_price:this.order.unit_price||undefined}]}).subscribe({next:()=>{this.success='سفارش فروش ایجاد و موجودی به‌صورت تراکنشی کسر شد.';this.refresh();},error:e=>this.error=e?.error?.detail||'ثبت سفارش انجام نشد.'});}
  createMovement(){this.error=''; if(!this.movement.product_id||this.movement.quantity<1){this.error='کالا و مقدار را وارد کنید.';return;} this.api.createMovement(this.movement).subscribe({next:()=>{this.success='گردش موجودی با موفقیت ثبت شد.';this.refresh();},error:e=>this.error=e?.error?.detail||'ثبت گردش موجودی انجام نشد.'});}
}
