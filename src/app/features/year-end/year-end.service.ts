import { Injectable, inject } from '@angular/core';
import { BackendApiService } from '../../core/services/backend-api.service';
import { Observable } from 'rxjs';
export interface Preview {period_id:number;period_name:string;status:string;net_income:number;revenue:number;expenses:number;balanced:boolean;can_close:boolean;retained_earnings_code:string;message:string}
export interface Finding {code:string;severity:string;title:string;detail:string;recommendation:string}
export interface Audit {period_id:number;score:number;risk_level:string;findings:Finding[]}
export interface Result {period_id:number;closing_journal_id:number;journal_no:string;next_period_id:number;next_period_code:string;next_period_name:string;status:string;message:string}
@Injectable({providedIn:'root'}) export class YearEndService { private api=inject(BackendApiService); preview(id:number):Observable<Preview>{return this.api.get<Preview>(`/api/v1/year-end/preview?period_id=${id}`)} audit(id:number):Observable<Audit>{return this.api.get<Audit>(`/api/v1/year-end/audit?period_id=${id}`)} close(id:number):Observable<Result>{return this.api.post<Result>(`/api/v1/year-end/close/${id}`,{})} }
