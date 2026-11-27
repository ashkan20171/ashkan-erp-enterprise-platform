import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
export interface Customer { id:number; code:string; name:string; email?:string; phone?:string; status:string; credit_limit:number; }
export interface Product { id:number; sku:string; name:string; category:string; unit:string; price:number; stock:number; min_stock:number; active:boolean; }
@Injectable({providedIn:'root'})
export class MasterDataService {
  private readonly http=inject(HttpClient); private readonly base='http://127.0.0.1:8000/api/v1/master-data';
  customers(q=''):Observable<Customer[]>{ return this.http.get<Customer[]>(`${this.base}/customers`,{params:new HttpParams({fromObject:{q}})}); }
  products(q=''):Observable<Product[]>{ return this.http.get<Product[]>(`${this.base}/products`,{params:new HttpParams({fromObject:{q}})}); }
  createCustomer(payload:Omit<Customer,'id'>){return this.http.post<Customer>(`${this.base}/customers`,payload);}
  updateCustomer(id:number,payload:Omit<Customer,'id'>){return this.http.put<Customer>(`${this.base}/customers/${id}`,payload);}
  deleteCustomer(id:number){return this.http.delete<{ok:boolean}>(`${this.base}/customers/${id}`);}
  createProduct(payload:Omit<Product,'id'>){return this.http.post<Product>(`${this.base}/products`,payload);}
  updateProduct(id:number,payload:Omit<Product,'id'>){return this.http.put<Product>(`${this.base}/products/${id}`,payload);}
  deleteProduct(id:number){return this.http.delete<{ok:boolean}>(`${this.base}/products/${id}`);}
}
