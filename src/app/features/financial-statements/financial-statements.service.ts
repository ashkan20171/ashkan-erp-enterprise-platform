import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
export interface StatementLine { account_code:string; account_name:string; amount:number; }
export interface Statements { period_id:number; period_name:string; revenue:StatementLine[]; expenses:StatementLine[]; assets:StatementLine[]; liabilities:StatementLine[]; equity:StatementLine[]; total_revenue:number; total_expenses:number; net_income:number; total_assets:number; total_liabilities:number; total_equity:number; balanced:boolean; }
export interface CashFlow { period_id:number; opening_cash:number; inflow:number; outflow:number; net_cash_change:number; closing_cash:number; }
export interface Period {id:number;code:string;name:string;start_date:string;end_date:string;status:string}
@Injectable({providedIn:'root'}) export class FinancialStatementsService {
 private http=inject(HttpClient); private base='http://127.0.0.1:8000/api/v1';
 periods(){return this.http.get<Period[]>(`${this.base}/accounting-core/periods`)}
 statements(periodId:number){return this.http.get<Statements>(`${this.base}/financial-statements`,{params:{period_id:periodId}})}
 cashFlow(periodId:number){return this.http.get<CashFlow>(`${this.base}/financial-statements/cash-flow`,{params:{period_id:periodId}})}
 close(periodId:number){return this.http.post<{status:string;message:string}>(`${this.base}/financial-statements/periods/${periodId}/close`,{})}
}
