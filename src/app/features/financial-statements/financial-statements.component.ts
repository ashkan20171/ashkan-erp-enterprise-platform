import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FinancialStatementsService, Statements, CashFlow, Period } from './financial-statements.service';
@Component({selector:'ash-financial-statements',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./financial-statements.component.html',styleUrls:['./financial-statements.component.scss']})
export class FinancialStatementsComponent {
 readonly api=inject(FinancialStatementsService); periods:Period[]=[]; selectedPeriod=0; statements?:Statements; cash?:CashFlow; tab:'income'|'balance'|'cash'='income'; error=''; success=''; busy=false;
 ngOnInit(){this.api.periods().subscribe({next:p=>{this.periods=p;if(p.length){this.selectedPeriod=p[0].id;this.load()}},error:e=>this.error=e?.error?.detail||'دوره‌های مالی دریافت نشد.'})}
 load(){if(!this.selectedPeriod)return;this.busy=true;this.error='';this.api.statements(this.selectedPeriod).subscribe({next:s=>this.statements=s,error:e=>this.error=e?.error?.detail||'گزارش مالی دریافت نشد.',complete:()=>this.busy=false});this.api.cashFlow(this.selectedPeriod).subscribe({next:c=>this.cash=c,error:e=>this.error=e?.error?.detail||'گزارش جریان نقدی دریافت نشد.'})}
 closePeriod(){if(!this.selectedPeriod||this.periods.find(p=>p.id===this.selectedPeriod)?.status!=='open')return;if(!confirm('دوره مالی بسته شود؟ پس از بستن، ثبت سند جدید در این دوره امکان‌پذیر نیست.'))return;this.api.close(this.selectedPeriod).subscribe({next:r=>{this.success=r.message;this.api.periods().subscribe(p=>{this.periods=p;this.load()})},error:e=>this.error=e?.error?.detail||'بستن دوره انجام نشد.'})}
 money(v:number|undefined){return Number(v||0)}
}
