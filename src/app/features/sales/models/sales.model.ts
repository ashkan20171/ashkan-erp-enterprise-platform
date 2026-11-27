export type SalesStatus = 'draft'|'sent'|'accepted'|'rejected'|'expired'|'issued'|'partially-paid'|'paid'|'cancelled'|'pending'|'fulfilled';
export interface Product { id:string; sku:string; name:string; category:string; unit:string; price:number; stock:number; active:boolean; }
export interface SalesDocumentItem { productId:string; productName:string; qty:number; unitPrice:number; discount:number; tax:number; }
export interface Quotation { id:string; customer:string; date:string; validUntil:string; status:SalesStatus; total:number; owner:string; items:SalesDocumentItem[]; }
export interface SalesOrder { id:string; customer:string; date:string; deliveryDate:string; status:SalesStatus; total:number; quotationId?:string; }
export interface Invoice { id:string; customer:string; date:string; dueDate:string; status:SalesStatus; total:number; paid:number; }
export interface Payment { id:string; invoiceId:string; customer:string; date:string; method:string; reference:string; amount:number; }
