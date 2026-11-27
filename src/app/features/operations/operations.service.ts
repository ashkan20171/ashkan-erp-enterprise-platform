import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface OperationsSummary { customers:number; products:number; sales_orders:number; stock_movements:number; low_stock_products:number; }
export interface SalesOrder { id:number; order_no:string; customer_id:number; status:string; total:number; created_by:string; created_at:string; items:any[]; }
export interface StockMovement { id:number; movement_no:string; product_id:number; movement_type:string; quantity:number; reference_type?:string; reference_id?:string; note?:string; created_by:string; created_at:string; }

@Injectable({providedIn:'root'})
export class OperationsService {
  private readonly http=inject(HttpClient); private readonly base='http://127.0.0.1:8000/api/v1/operations';
  summary():Observable<OperationsSummary>{return this.http.get<OperationsSummary>(`${this.base}/summary`);}
  orders():Observable<SalesOrder[]>{return this.http.get<SalesOrder[]>(`${this.base}/orders`);}
  movements(productId?:number):Observable<StockMovement[]>{return this.http.get<StockMovement[]>(`${this.base}/stock-movements`,{params:productId?{product_id:productId}:{}});}
  createMovement(payload:{product_id:number;movement_type:string;quantity:number;note?:string}){return this.http.post<StockMovement>(`${this.base}/stock-movements`,payload);}
  createOrder(payload:{customer_id:number;items:{product_id:number;quantity:number;unit_price?:number}[];note?:string}){return this.http.post<SalesOrder>(`${this.base}/orders`,payload);}
}
