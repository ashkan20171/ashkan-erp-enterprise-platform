import { Injectable, computed, signal } from '@angular/core';
import { Invoice, Payment, Product, Quotation, SalesOrder } from '../models/sales.model';

@Injectable({providedIn:'root'})
export class SalesService {
 readonly products=signal<Product[]>([
  {id:'p1',sku:'LAP-001',name:'Laptop Pro 14',category:'Electronics',unit:'دستگاه',price:78000000,stock:24,active:true},
  {id:'p2',sku:'MON-027',name:'Monitor 27" 4K',category:'Electronics',unit:'دستگاه',price:32000000,stock:12,active:true},
  {id:'p3',sku:'LIC-365',name:'Business License',category:'Software',unit:'مجوز',price:12500000,stock:999,active:true},
  {id:'p4',sku:'SRV-001',name:'Consulting Service',category:'Services',unit:'ساعت',price:4500000,stock:0,active:true},
 ]);
 readonly quotations=signal<Quotation[]>([
  {id:'QT-1048',customer:'پارس فناوری آریا',date:'1405/09/04',validUntil:'1405/09/14',status:'sent',total:185000000,owner:'مریم احمدی',items:[]},
  {id:'QT-1047',customer:'راهکار نوین شرق',date:'1405/09/03',validUntil:'1405/09/13',status:'accepted',total:92000000,owner:'علی رضایی',items:[]},
  {id:'QT-1046',customer:'پیشگامان داده',date:'1405/09/02',validUntil:'1405/09/12',status:'draft',total:45000000,owner:'مریم احمدی',items:[]},
 ]);
 readonly orders=signal<SalesOrder[]>([
  {id:'SO-2081',customer:'پارس فناوری آریا',date:'1405/09/05',deliveryDate:'1405/09/10',status:'fulfilled',total:145000000,quotationId:'QT-1042'},
  {id:'SO-2080',customer:'نگین تجارت',date:'1405/09/05',deliveryDate:'1405/09/11',status:'pending',total:78000000},
  {id:'SO-2079',customer:'راهکار نوین شرق',date:'1405/09/04',deliveryDate:'1405/09/09',status:'accepted',total:92000000,quotationId:'QT-1047'},
 ]);
 readonly invoices=signal<Invoice[]>([
  {id:'INV-3021',customer:'پارس فناوری آریا',date:'1405/09/05',dueDate:'1405/09/20',status:'partially-paid',total:145000000,paid:90000000},
  {id:'INV-3020',customer:'نگین تجارت',date:'1405/09/04',dueDate:'1405/09/18',status:'issued',total:78000000,paid:0},
  {id:'INV-3019',customer:'راهکار نوین شرق',date:'1405/09/03',dueDate:'1405/09/17',status:'paid',total:92000000,paid:92000000},
 ]);
 readonly payments=signal<Payment[]>([
  {id:'PAY-8841',invoiceId:'INV-3021',customer:'پارس فناوری آریا',date:'1405/09/06',method:'انتقال بانکی',reference:'TRX-88211',amount:50000000},
  {id:'PAY-8840',invoiceId:'INV-3019',customer:'راهکار نوین شرق',date:'1405/09/05',method:'درگاه',reference:'GW-77109',amount:92000000},
 ]);
 readonly totals=computed(()=>({sales:this.orders().reduce((s,x)=>s+x.total,0),invoiced:this.invoices().reduce((s,x)=>s+x.total,0),paid:this.invoices().reduce((s,x)=>s+x.paid,0),outstanding:this.invoices().reduce((s,x)=>s+(x.total-x.paid),0)}));
 addPayment(payment:Payment){this.payments.update(v=>[payment,...v]); this.invoices.update(v=>v.map(i=>i.id===payment.invoiceId?{...i,paid:Math.min(i.total,i.paid+payment.amount),status:i.paid+payment.amount>=i.total?'paid':'partially-paid'}:i));}
}
