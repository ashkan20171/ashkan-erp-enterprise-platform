import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
export interface PurchaseOrder {id:number;order_no:string;supplier_id:number;status:string;total:number;created_by:string;created_at:string;items:any[]}
export interface Invoice {id:number;invoice_no:string;purchase_order_id:number;supplier_id:number;total:number;paid:number;status:string;created_by:string;created_at:string}
export interface Payment {id:number;payment_no:string;invoice_id:number;amount:number;method:string;reference?:string;created_by:string;created_at:string}
export interface FinanceSummary {purchase_orders:number;goods_receipts:number;purchase_invoices:number;supplier_payments:number;accounts_payable:number;inventory_receipts:number;journal_entries:number}
@Injectable({providedIn:'root'})
export class ProcurementFinanceService {
 private http=inject(HttpClient); private base='http://127.0.0.1:8000/api/v1/procurement-finance';
 summary(){return this.http.get<FinanceSummary>(`${this.base}/summary`)}
 orders(){return this.http.get<PurchaseOrder[]>(`${this.base}/orders`)}
 invoices(){return this.http.get<Invoice[]>(`${this.base}/invoices`)}
 payments(){return this.http.get<Payment[]>(`${this.base}/payments`)}
 createOrder(payload:any){return this.http.post<PurchaseOrder>(`${this.base}/orders`,payload)}
 receive(payload:any){return this.http.post(`${this.base}/receipts`,payload)}
 createInvoice(payload:any){return this.http.post<Invoice>(`${this.base}/invoices`,payload)}
 pay(payload:any){return this.http.post<Payment>(`${this.base}/payments`,payload)}
 journal(){return this.http.get<any[]>(`${this.base}/journal`)}
}
