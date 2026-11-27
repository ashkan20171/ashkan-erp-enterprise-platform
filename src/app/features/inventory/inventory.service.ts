import { Injectable, signal, computed } from '@angular/core';

export interface InventoryProduct { id:string; sku:string; name:string; category:string; warehouse:string; onHand:number; reserved:number; incoming:number; minStock:number; unitValue:number; status:'healthy'|'low'|'out'; }
export interface Warehouse { id:string; name:string; code:string; manager:string; capacity:number; utilization:number; }
export interface StockMovement { id:string; type:'receipt'|'issue'|'transfer'|'adjustment'; reference:string; product:string; warehouse:string; quantity:number; date:string; status:string; }

@Injectable({providedIn:'root'})
export class InventoryService {
  readonly products = signal<InventoryProduct[]>([
    {id:'P-001',sku:'LAP-PRO-14',name:'Laptop Pro 14',category:'لپ‌تاپ',warehouse:'انبار مرکزی',onHand:42,reserved:8,incoming:20,minStock:10,unitValue:780000000,status:'healthy'},
    {id:'P-002',sku:'MON-27-4K',name:'مانیتور 27 اینچ 4K',category:'نمایشگر',warehouse:'انبار مرکزی',onHand:7,reserved:2,incoming:12,minStock:10,unitValue:165000000,status:'low'},
    {id:'P-003',sku:'PRN-X100',name:'Printer X100',category:'پرینتر',warehouse:'انبار شعبه غرب',onHand:0,reserved:0,incoming:8,minStock:5,unitValue:94000000,status:'out'},
    {id:'P-004',sku:'KB-MECH-01',name:'Mechanical Keyboard',category:'لوازم جانبی',warehouse:'انبار مرکزی',onHand:85,reserved:14,incoming:30,minStock:20,unitValue:18500000,status:'healthy'},
    {id:'P-005',sku:'SSD-1TB-NV',name:'NVMe SSD 1TB',category:'ذخیره‌سازی',warehouse:'انبار مرکزی',onHand:19,reserved:5,incoming:10,minStock:12,unitValue:49000000,status:'healthy'}
  ]);
  readonly warehouses = signal<Warehouse[]>([
    {id:'W-01',name:'انبار مرکزی',code:'WH-MAIN',manager:'علی رضایی',capacity:10000,utilization:78},
    {id:'W-02',name:'انبار شعبه غرب',code:'WH-WEST',manager:'سارا محمدی',capacity:4000,utilization:54},
    {id:'W-03',name:'انبار شعبه شرق',code:'WH-EAST',manager:'رضا کریمی',capacity:3000,utilization:36}
  ]);
  readonly movements = signal<StockMovement[]>([
    {id:'GR-1042',type:'receipt',reference:'PO-2088',product:'Laptop Pro 14',warehouse:'انبار مرکزی',quantity:20,date:'1405/09/05',status:'تأییدشده'},
    {id:'GI-7781',type:'issue',reference:'SO-4412',product:'Laptop Pro 14',warehouse:'انبار مرکزی',quantity:8,date:'1405/09/05',status:'ثبت‌شده'},
    {id:'TR-0314',type:'transfer',reference:'TR-0314',product:'Mechanical Keyboard',warehouse:'مرکزی → غرب',quantity:12,date:'1405/09/04',status:'در مسیر'},
    {id:'AD-0098',type:'adjustment',reference:'ADJ-0098',product:'NVMe SSD 1TB',warehouse:'انبار مرکزی',quantity:-2,date:'1405/09/03',status:'تأییدشده'}
  ]);
  readonly totals = computed(() => {
    const products=this.products();
    return { products:products.length, onHand:products.reduce((s,p)=>s+p.onHand,0), reserved:products.reduce((s,p)=>s+p.reserved,0), incoming:products.reduce((s,p)=>s+p.incoming,0), low:products.filter(p=>p.status==='low').length, out:products.filter(p=>p.status==='out').length, value:products.reduce((s,p)=>s+p.onHand*p.unitValue,0) };
  });
}
