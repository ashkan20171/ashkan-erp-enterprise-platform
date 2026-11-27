import { Injectable, computed, signal } from '@angular/core';
import { PurchaseInvoice, PurchaseOrder, PurchasePayment, PurchaseRequest, Supplier } from '../models/purchasing.models';

@Injectable({providedIn:'root'})
export class PurchasingService {
  readonly suppliers = signal<Supplier[]>([
    {id:'SUP-001',name:'پارس تجهیز شرق',category:'تجهیزات صنعتی',phone:'021-44581230',city:'تهران',rating:4.8,active:true},
    {id:'SUP-002',name:'آریا مواد اولیه',category:'مواد اولیه',phone:'021-88342010',city:'تهران',rating:4.5,active:true},
    {id:'SUP-003',name:'فناوران شبکه نوین',category:'فناوری اطلاعات',phone:'026-33112290',city:'کرج',rating:4.2,active:true},
    {id:'SUP-004',name:'پیشگامان بسته‌بندی',category:'بسته‌بندی',phone:'031-36671020',city:'اصفهان',rating:4.1,active:false}
  ]);
  readonly requests = signal<PurchaseRequest[]>([
    {id:'PR-1048',requester:'سارا احمدی',department:'تولید',items:6,total:185000000,priority:'high',status:'pending',date:'۱۴۰۵/۰۹/۰۵'},
    {id:'PR-1047',requester:'امیر رضایی',department:'فناوری اطلاعات',items:3,total:92000000,priority:'normal',status:'approved',date:'۱۴۰۵/۰۹/۰۴'},
    {id:'PR-1046',requester:'مریم کریمی',department:'اداری',items:8,total:46000000,priority:'low',status:'approved',date:'۱۴۰۵/۰۹/۰۲'},
    {id:'PR-1045',requester:'رضا مرادی',department:'تولید',items:4,total:73000000,priority:'normal',status:'rejected',date:'۱۴۰۵/۰۸/۲۹'}
  ]);
  readonly orders = signal<PurchaseOrder[]>([
    {id:'PO-2058',supplier:'پارس تجهیز شرق',items:12,total:428000000,status:'ordered',expectedDate:'۱۴۰۵/۰۹/۱۲'},
    {id:'PO-2057',supplier:'آریا مواد اولیه',items:8,total:276000000,status:'partially-received',expectedDate:'۱۴۰۵/۰۹/۰۸'},
    {id:'PO-2056',supplier:'فناوران شبکه نوین',items:5,total:184000000,status:'received',expectedDate:'۱۴۰۵/۰۹/۰۶'},
    {id:'PO-2055',supplier:'پیشگامان بسته‌بندی',items:10,total:97000000,status:'closed',expectedDate:'۱۴۰۵/۰۹/۰۳'}
  ]);
  readonly invoices = signal<PurchaseInvoice[]>([
    {id:'PI-7812',supplier:'پارس تجهیز شرق',total:428000000,paid:214000000,dueDate:'۱۴۰۵/۰۹/۲۰',status:'partially-paid'},
    {id:'PI-7811',supplier:'آریا مواد اولیه',total:276000000,paid:276000000,dueDate:'۱۴۰۵/۰۹/۱۰',status:'paid'},
    {id:'PI-7810',supplier:'فناوران شبکه نوین',total:184000000,paid:0,dueDate:'۱۴۰۵/۰۹/۰۷',status:'overdue'}
  ]);
  readonly payments = signal<PurchasePayment[]>([
    {id:'PAY-4501',supplier:'آریا مواد اولیه',amount:276000000,method:'انتقال بانکی',date:'۱۴۰۵/۰۹/۰۶',reference:'TRX-99182'},
    {id:'PAY-4500',supplier:'پارس تجهیز شرق',amount:214000000,method:'چک',date:'۱۴۰۵/۰۹/۰۵',reference:'CHK-2841'},
    {id:'PAY-4499',supplier:'فناوران شبکه نوین',amount:92000000,method:'انتقال بانکی',date:'۱۴۰۵/۰۹/۰۳',reference:'TRX-99014'}
  ]);
  readonly totals = computed(() => {
    const invoices = this.invoices();
    return { purchases: this.orders().reduce((s,o)=>s+o.total,0), pendingRequests: this.requests().filter(r=>r.status==='pending').length, openOrders: this.orders().filter(o=>!['closed','received'].includes(o.status)).length, invoiced: invoices.reduce((s,i)=>s+i.total,0), paid: invoices.reduce((s,i)=>s+i.paid,0), outstanding: invoices.reduce((s,i)=>s+(i.total-i.paid),0) };
  });
}
