import { Component, inject } from '@angular/core';
import { CommonModule, CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AccountingCoreService, Account, Period, Journal } from './accounting-core.service';
@Component({selector:'ash-accounting-core',standalone:true,imports:[CommonModule,FormsModule,CurrencyPipe],templateUrl:'./accounting-core.component.html',styleUrls:['./accounting-core.component.scss']})
export class AccountingCoreComponent {
 readonly api=inject(AccountingCoreService); tab:'journals'|'ledger'|'trial'|'accounts'='journals'; summary:any={accounts:0,draft_journals:0,posted_journals:0,total_debit:0,total_credit:0,balanced:true}; accounts:Account[]=[]; periods:Period[]=[]; journals:Journal[]=[]; ledger:any[]=[]; trial:any[]=[]; error=''; success=''; selectedAccount=''; selectedPeriod=0;
 form={entry_date:'1405/08/05',description:'ثبت سند حسابداری',reference_type:'manual',reference_id:'',lines:[{account_code:'1100',description:'',debit:0,credit:0},{account_code:'4100',description:'',debit:0,credit:0}]};
 ngOnInit(){this.refresh()}
 refresh(){this.api.summary().subscribe(x=>this.summary=x);this.api.accounts().subscribe(x=>this.accounts=x);this.api.periods().subscribe(x=>{this.periods=x;if(!this.selectedPeriod&&x.length)this.selectedPeriod=x[0].id});this.api.journals().subscribe(x=>this.journals=x);this.loadLedger();this.api.trialBalance().subscribe(x=>this.trial=x)}
 loadLedger(){this.api.ledger(this.selectedAccount||undefined).subscribe(x=>this.ledger=x)}
 addLine(){this.form.lines.push({account_code:'1100',description:'',debit:0,credit:0})}
 removeLine(i:number){if(this.form.lines.length>2)this.form.lines.splice(i,1)}
 create(){this.error='';this.success='';if(!this.selectedPeriod){this.error='دوره مالی را انتخاب کنید.';return}if(!this.form.description.trim()){this.error='شرح سند الزامی است.';return}const payload={...this.form,period_id:this.selectedPeriod,entry_date:this.form.entry_date};this.api.create(payload).subscribe({next:()=>{this.success='سند متوازن با موفقیت ایجاد شد.';this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت سند انجام نشد.'})}
 post(j:Journal){this.api.post(j.id).subscribe({next:()=>{this.success=`سند ${j.journal_no} ثبت قطعی شد.`;this.refresh()},error:e=>this.error=e?.error?.detail||'ثبت قطعی انجام نشد.'})}
 unpost(j:Journal){this.api.unpost(j.id).subscribe({next:()=>{this.success=`سند ${j.journal_no} برگشت داده شد.`;this.refresh()},error:e=>this.error=e?.error?.detail||'برگشت سند انجام نشد.'})}
 totalDebit(){return this.form.lines.reduce((s,x)=>s+Number(x.debit||0),0)} totalCredit(){return this.form.lines.reduce((s,x)=>s+Number(x.credit||0),0)} balanced(){return this.totalDebit()>0&&this.totalDebit()===this.totalCredit()}
}
