import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
export interface Account {id:number;code:string;name:string;account_type:string;parent_code?:string;normal_balance:string;active:boolean}
export interface Period {id:number;code:string;name:string;start_date:string;end_date:string;status:string}
export interface Line {id?:number;journal_id?:number;line_no?:number;account_code:string;description:string;debit:number;credit:number}
export interface Journal {id:number;journal_no:string;period_id:number;entry_date:string;description:string;reference_type?:string;reference_id?:string;status:string;created_by:string;posted_by?:string;lines:Line[]}
export interface Summary {accounts:number;draft_journals:number;posted_journals:number;total_debit:number;total_credit:number;balanced:boolean}
@Injectable({providedIn:'root'}) export class AccountingCoreService {
 private http=inject(HttpClient); private base='http://127.0.0.1:8000/api/v1/accounting-core';
 summary(){return this.http.get<Summary>(`${this.base}/summary`)} accounts(){return this.http.get<Account[]>(`${this.base}/accounts`)} periods(){return this.http.get<Period[]>(`${this.base}/periods`)} journals(){return this.http.get<Journal[]>(`${this.base}/journals`)} ledger(account?:string){return this.http.get<any[]>(`${this.base}/ledger`,{params:account?{account_code:account}:{}})} trialBalance(){return this.http.get<any[]>(`${this.base}/trial-balance`)} create(payload:any){return this.http.post<Journal>(`${this.base}/journals`,payload)} post(id:number){return this.http.post<Journal>(`${this.base}/journals/${id}/post`,{})} unpost(id:number){return this.http.post<Journal>(`${this.base}/journals/${id}/unpost`,{})}
}
