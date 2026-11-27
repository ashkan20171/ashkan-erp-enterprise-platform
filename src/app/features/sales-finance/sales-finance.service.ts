import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
export interface SalesInvoice {id:number;invoice_no:string;sales_order_id:number;customer_id:number;total:number;paid:number;status:string;created_by:string;created_at:string}
export interface CustomerPayment {id:number;payment_no:string;invoice_id:number;amount:number;method:string;reference?:string;created_by:string;created_at:string}
export interface SalesOrder {id:number;order_no:string;customer_id:number;status:string;total:number;created_by:string;created_at:string}
export interface Summary {sales_orders:number;sales_invoices:number;customer_payments:number;accounts_receivable:number;cash_collected:number;journal_entries:number}
@Injectable({providedIn:'root'}) export class SalesFinanceService {
 private http=inject(HttpClient); private base='http://127.0.0.1:8000/api/v1/sales-finance';
 summary(){return this.http.get<Summary>(`${this.base}/summary`)} orders(){return this.http.get<SalesOrder[]>(`${this.base}/orders`)} invoices(){return this.http.get<SalesInvoice[]>(`${this.base}/invoices`)} payments(){return this.http.get<CustomerPayment[]>(`${this.base}/payments`)} createInvoice(sales_order_id:number){return this.http.post<SalesInvoice>(`${this.base}/invoices`,{sales_order_id})} pay(payload:any){return this.http.post<CustomerPayment>(`${this.base}/payments`,payload)}
}
