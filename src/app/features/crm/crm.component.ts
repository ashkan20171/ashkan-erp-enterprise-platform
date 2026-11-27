import { CommonModule } from '@angular/common';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';

interface Customer { id:string; name:string; company:string; email:string; phone:string; type:string; status:'Active'|'Lead'|'Inactive'; value:number; }
interface Lead { id:string; name:string; company:string; source:string; owner:string; score:number; stage:string; }
interface Opportunity { id:string; title:string; company:string; value:number; probability:number; stage:string; owner:string; closeDate:string; }
interface Activity { id:string; type:string; title:string; customer:string; owner:string; date:string; status:string; }

@Component({
  selector:'ash-crm', standalone:true, imports:[CommonModule, FormsModule, RouterLink, ActionModalComponent],
  template:`
  <div class="page"><ash-action-modal [open]="modal" [title]="actionLabel()" description="اطلاعات رکورد جدید را وارد کنید." (close)="modal=false" (submitted)="createRecord($event)"/>
    <header class="heading">
      <div><span class="eyebrow">CUSTOMER RELATIONSHIP MANAGEMENT</span><h1>CRM</h1><p>مدیریت مشتریان، سرنخ‌ها، فرصت‌های فروش و تعاملات در یک مرکز واحد.</p></div>
      <div class="heading-actions"><button class="secondary" (click)="refresh()">↻ بروزرسانی</button><button class="primary" (click)="modal=true">＋ {{actionLabel()}}</button></div>
    </header>

    <section class="stats">
      <article><span class="stat-icon purple">◉</span><div><small>مشتریان فعال</small><strong>{{activeCustomers()}}</strong><em>+8.2% این ماه</em></div></article>
      <article><span class="stat-icon blue">◌</span><div><small>سرنخ‌های باز</small><strong>{{leads().length}}</strong><em>12 سرنخ جدید</em></div></article>
      <article><span class="stat-icon green">◈</span><div><small>ارزش فرصت‌ها</small><strong>{{formatMoney(pipelineValue())}}</strong><em>{{pipelineCount()}} فرصت فعال</em></div></article>
      <article><span class="stat-icon orange">◷</span><div><small>پیگیری‌های امروز</small><strong>{{pendingActivities()}}</strong><em>نیازمند اقدام</em></div></article>
    </section>

    <nav class="tabs">
      <a [routerLink]="['/crm']" [class.active]="section()==='overview'">نمای کلی</a>
      <a [routerLink]="['/crm','customers']" [class.active]="section()==='customers'">مشتریان</a>
      <a [routerLink]="['/crm','leads']" [class.active]="section()==='leads'">سرنخ‌ها</a>
      <a [routerLink]="['/crm','opportunities']" [class.active]="section()==='opportunities'">فرصت‌ها</a>
      <a [routerLink]="['/crm','activities']" [class.active]="section()==='activities'">فعالیت‌ها</a>
    </nav>

    @if(section()==='overview') {
      <div class="grid">
        <section class="card pipeline"><div class="card-head"><div><h2>Sales Pipeline</h2><p>مراحل فرصت‌های فروش</p></div><span class="chip">{{formatMoney(pipelineValue())}}</span></div>
          <div class="pipeline-grid">@for(stage of stages; track stage.name){<div class="stage"><div class="stage-head"><span>{{stage.name}}</span><b>{{stage.items.length}}</b></div><div class="stage-value">{{formatMoney(stage.items.reduce(sum,0))}}</div>@for(item of stage.items;track item.id){<div class="deal"><strong>{{item.title}}</strong><span>{{item.company}}</span><div><b>{{formatMoney(item.value)}}</b><small>{{item.probability}}%</small></div></div>}</div>}</div>
        </section>
        <section class="card"><div class="card-head"><div><h2>فعالیت‌های اخیر</h2><p>آخرین تعاملات CRM</p></div><a [routerLink]="['/crm','activities']">مشاهده همه</a></div><div class="timeline">@for(item of activities().slice(0,6);track item.id){<div class="timeline-item"><span class="dot"></span><div><strong>{{item.title}}</strong><p>{{item.customer}} · {{item.owner}}</p><small>{{item.date}}</small></div><span class="activity-type">{{item.type}}</span></div>}</div></section>
      </div>
      <section class="card table-card"><div class="card-head"><div><h2>مشتریان اخیر</h2><p>آخرین مشتریان ثبت‌شده</p></div><a [routerLink]="['/crm','customers']">مشاهده همه</a></div><table><thead><tr><th>مشتری</th><th>شرکت</th><th>نوع</th><th>ارزش</th><th>وضعیت</th></tr></thead><tbody>@for(c of customers().slice(0,5);track c.id){<tr><td><div class="customer"><span>{{initials(c.name)}}</span><div><strong>{{c.name}}</strong><small>{{c.email}}</small></div></div></td><td>{{c.company}}</td><td>{{c.type}}</td><td>{{formatMoney(c.value)}}</td><td><span class="status" [class.inactive]="c.status==='Inactive'">{{c.status}}</span></td></tr>}</tbody></table></section>
    } @else if(section()==='customers') { <section class="card table-card"><div class="toolbar"><input [(ngModel)]="query" placeholder="جستجوی مشتری، شرکت یا ایمیل..."/><select [(ngModel)]="statusFilter"><option value="">همه وضعیت‌ها</option><option>Active</option><option>Lead</option><option>Inactive</option></select></div><table><thead><tr><th>مشتری</th><th>شرکت</th><th>تلفن</th><th>نوع</th><th>ارزش</th><th>وضعیت</th><th></th></tr></thead><tbody>@for(c of filteredCustomers();track c.id){<tr><td><div class="customer"><span>{{initials(c.name)}}</span><div><strong>{{c.name}}</strong><small>{{c.email}}</small></div></div></td><td>{{c.company}}</td><td>{{c.phone}}</td><td>{{c.type}}</td><td>{{formatMoney(c.value)}}</td><td><span class="status" [class.inactive]="c.status==='Inactive'">{{c.status}}</span></td><td><button class="more">•••</button></td></tr>}</tbody></table></section>
    } @else if(section()==='leads') { <section class="card table-card"><div class="toolbar"><input [(ngModel)]="query" placeholder="جستجوی Lead..."/><select [(ngModel)]="stageFilter"><option value="">همه مراحل</option><option>New</option><option>Qualified</option><option>Contacted</option><option>Nurturing</option></select></div><table><thead><tr><th>Lead</th><th>شرکت</th><th>منبع</th><th>امتیاز</th><th>مرحله</th><th>مسئول</th></tr></thead><tbody>@for(l of filteredLeads();track l.id){<tr><td><strong>{{l.name}}</strong></td><td>{{l.company}}</td><td>{{l.source}}</td><td><span class="score">{{l.score}}</span></td><td><span class="stage-badge">{{l.stage}}</span></td><td>{{l.owner}}</td></tr>}</tbody></table></section>
    } @else if(section()==='opportunities') { <section class="card table-card"><div class="toolbar"><input [(ngModel)]="query" placeholder="جستجوی فرصت..."/></div><table><thead><tr><th>فرصت</th><th>شرکت</th><th>ارزش</th><th>احتمال</th><th>مرحله</th><th>تاریخ بسته‌شدن</th></tr></thead><tbody>@for(o of filteredOpportunities();track o.id){<tr><td><strong>{{o.title}}</strong><small class="block">{{o.owner}}</small></td><td>{{o.company}}</td><td>{{formatMoney(o.value)}}</td><td><div class="prob"><span [style.width.%]="o.probability"></span><small>{{o.probability}}%</small></div></td><td><span class="stage-badge">{{o.stage}}</span></td><td>{{o.closeDate}}</td></tr>}</tbody></table></section>
    } @else { <section class="card table-card"><div class="toolbar"><input [(ngModel)]="query" placeholder="جستجوی فعالیت..."/><select [(ngModel)]="activityFilter"><option value="">همه انواع</option><option>Call</option><option>Meeting</option><option>Task</option><option>Email</option></select></div><table><thead><tr><th>فعالیت</th><th>مشتری</th><th>مسئول</th><th>زمان</th><th>وضعیت</th></tr></thead><tbody>@for(a of filteredActivities();track a.id){<tr><td><strong>{{a.title}}</strong><small class="block">{{a.type}}</small></td><td>{{a.customer}}</td><td>{{a.owner}}</td><td>{{a.date}}</td><td><span class="status" [class.inactive]="a.status!=='Completed'">{{a.status}}</span></td></tr>}</tbody></table></section>}
  </div>`,
  styles:[`:host{display:block}.page{padding:32px}.heading{display:flex;justify-content:space-between;align-items:end;gap:20px}.eyebrow{font-size:10px;letter-spacing:.14em;color:var(--text-muted)}h1{font-size:34px;margin:8px 0}p{color:var(--text-secondary);margin:0}.heading-actions{display:flex;gap:10px}.primary,.secondary{border:0;border-radius:12px;padding:12px 17px;font-weight:800;cursor:pointer}.primary{background:var(--primary);color:#fff}.secondary{background:var(--surface-card);color:var(--text-primary);border:1px solid var(--border)}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:15px;margin:28px 0}.stats article{background:var(--surface-card);border:1px solid var(--border);border-radius:18px;padding:18px;display:flex;gap:13px;align-items:center;box-shadow:var(--shadow)}.stat-icon{width:44px;height:44px;border-radius:13px;display:grid;place-items:center;font-size:20px}.purple{background:#efedff;color:#6557ee}.blue{background:#eaf5ff;color:#3d8eea}.green{background:#e9f9f0;color:#1e9a60}.orange{background:#fff1e4;color:#e18435}.stats small{display:block;color:var(--text-muted)}.stats strong{display:block;font-size:23px;margin:3px 0}.stats em{font-size:11px;color:#2d9c68;font-style:normal}.tabs{display:flex;gap:5px;margin-bottom:18px;border-bottom:1px solid var(--border);overflow:auto}.tabs a{padding:12px 16px;text-decoration:none;color:var(--text-secondary);white-space:nowrap;border-bottom:2px solid transparent}.tabs a.active{color:var(--primary);border-color:var(--primary);font-weight:800}.grid{display:grid;grid-template-columns:1.6fr .9fr;gap:18px}.card{background:var(--surface-card);border:1px solid var(--border);border-radius:20px;overflow:hidden;box-shadow:var(--shadow)}.card-head{display:flex;justify-content:space-between;align-items:center;padding:20px;border-bottom:1px solid var(--border)}h2{font-size:17px;margin:0 0 4px}.card-head a{color:var(--primary);text-decoration:none;font-size:12px;font-weight:800}.chip{background:var(--primary-soft);color:var(--primary);padding:7px 10px;border-radius:9px;font-weight:800}.pipeline-grid{display:grid;grid-template-columns:repeat(4,minmax(160px,1fr));gap:10px;padding:16px;overflow:auto}.stage{min-width:160px}.stage-head{display:flex;justify-content:space-between;font-size:12px;color:var(--text-secondary)}.stage-head b{background:var(--surface-soft);padding:2px 7px;border-radius:8px}.stage-value{font-weight:900;margin:8px 0 10px}.deal{padding:12px;background:var(--surface-soft);border:1px solid var(--border);border-radius:13px;margin-bottom:9px}.deal strong{display:block;font-size:12px}.deal>span{display:block;color:var(--text-muted);font-size:10px;margin:4px 0 9px}.deal div{display:flex;justify-content:space-between;align-items:center}.deal div b{font-size:11px}.deal small{color:var(--text-muted)}.timeline{padding:8px 20px}.timeline-item{display:flex;gap:10px;padding:13px 0;border-bottom:1px solid var(--border);align-items:flex-start}.timeline-item:last-child{border:0}.dot{width:9px;height:9px;background:var(--primary);border-radius:50%;margin-top:7px;box-shadow:0 0 0 5px var(--primary-soft)}.timeline-item div{flex:1}.timeline-item strong{font-size:12px}.timeline-item p,.timeline-item small{font-size:10px;color:var(--text-muted);margin-top:4px}.activity-type{font-size:9px;padding:5px 7px;border-radius:7px;background:var(--surface-soft);color:var(--text-secondary)}.table-card{margin-top:18px}.toolbar{display:flex;gap:10px;padding:16px;border-bottom:1px solid var(--border)}.toolbar input,.toolbar select{border:1px solid var(--border);background:var(--surface-card);color:var(--text-primary);padding:11px 13px;border-radius:10px}.toolbar input{flex:1}table{width:100%;border-collapse:collapse}th,td{text-align:right;padding:15px 18px;border-bottom:1px solid var(--border);font-size:12px}th{font-size:10px;color:var(--text-muted)}.customer{display:flex;align-items:center;gap:10px}.customer>span{width:36px;height:36px;border-radius:11px;background:var(--primary-soft);color:var(--primary);display:grid;place-items:center;font-weight:900}.customer small,.block{display:block;color:var(--text-muted);font-size:10px;margin-top:3px}.status,.stage-badge,.score{display:inline-block;padding:5px 9px;border-radius:8px;font-size:10px;font-weight:800;background:#e9f8f0;color:#168052}.status.inactive{background:#fff0e5;color:#b7672d}.stage-badge{background:var(--primary-soft);color:var(--primary)}.score{background:#fff1dc;color:#a8641f}.more{border:0;background:transparent}.prob{display:flex;align-items:center;gap:8px;width:100px}.prob span{display:block;height:5px;border-radius:10px;background:var(--primary);max-width:65px}.prob small{color:var(--text-muted)}@media(max-width:1050px){.stats{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}}@media(max-width:700px){.page{padding:18px}.heading{align-items:flex-start;flex-direction:column}.heading-actions{width:100%}.heading-actions button{flex:1}.stats{grid-template-columns:1fr}.table-card{overflow:auto}table{min-width:850px}.tabs{margin-inline:-18px;padding-inline:18px}}`]
})
export class CrmComponent {
  section=signal('overview'); query=''; statusFilter=''; stageFilter=''; activityFilter='';
  readonly customers=signal<Customer[]>([
    {id:'c1',name:'سارا احمدی',company:'پارس فناوری',email:'sara@pars.local',phone:'021-44001122',type:'Corporate',status:'Active',value:1280000000},
    {id:'c2',name:'محمد رضایی',company:'راهکار نوین',email:'m.rezaei@rahkar.local',phone:'021-77001234',type:'Business',status:'Active',value:860000000},
    {id:'c3',name:'نگار کریمی',company:'پیشگامان شرق',email:'negar@pishgaman.local',phone:'021-22114567',type:'Corporate',status:'Active',value:540000000},
    {id:'c4',name:'علی موسوی',company:'آتیه تجارت',email:'ali@atieh.local',phone:'021-88990011',type:'Individual',status:'Lead',value:180000000},
    {id:'c5',name:'شرکت آریا',company:'آریا صنعت',email:'sales@arya.local',phone:'021-33554411',type:'Corporate',status:'Inactive',value:320000000}
  ]);
  readonly leads=signal<Lead[]>([
    {id:'l1',name:'رضا نادری',company:'داده‌پردازان',source:'Website',owner:'سارا احمدی',score:91,stage:'Qualified'},
    {id:'l2',name:'مینا مرادی',company:'نگین تجارت',source:'Referral',owner:'محمد رضایی',score:82,stage:'Contacted'},
    {id:'l3',name:'امیر حسینی',company:'صنایع البرز',source:'Campaign',owner:'سارا احمدی',score:76,stage:'New'},
    {id:'l4',name:'الهام اکبری',company:'راهکار فردا',source:'LinkedIn',owner:'نگار کریمی',score:68,stage:'Nurturing'}
  ]);
  readonly opportunities=signal<Opportunity[]>([
    {id:'o1',title:'قرارداد ERP سازمانی',company:'پارس فناوری',value:1850000000,probability:80,stage:'Negotiation',owner:'سارا احمدی',closeDate:'1405/09/18'},
    {id:'o2',title:'استقرار CRM',company:'داده‌پردازان',value:920000000,probability:65,stage:'Proposal',owner:'محمد رضایی',closeDate:'1405/09/24'},
    {id:'o3',title:'مجوز کاربران سازمانی',company:'راهکار نوین',value:640000000,probability:45,stage:'Qualified',owner:'نگار کریمی',closeDate:'1405/10/02'},
    {id:'o4',title:'ماژول انبار',company:'صنایع البرز',value:420000000,probability:35,stage:'New',owner:'سارا احمدی',closeDate:'1405/10/11'}
  ]);
  readonly activities=signal<Activity[]>([
    {id:'a1',type:'Call',title:'تماس پیگیری قرارداد',customer:'پارس فناوری',owner:'سارا احمدی',date:'امروز، 09:30',status:'Pending'},
    {id:'a2',type:'Meeting',title:'جلسه معرفی ERP',customer:'داده‌پردازان',owner:'محمد رضایی',date:'امروز، 11:00',status:'Completed'},
    {id:'a3',type:'Task',title:'ارسال پیش‌فاکتور',customer:'راهکار نوین',owner:'نگار کریمی',date:'امروز، 13:15',status:'Pending'},
    {id:'a4',type:'Email',title:'پاسخ به درخواست مشتری',customer:'پیشگامان شرق',owner:'سارا احمدی',date:'دیروز، 16:20',status:'Completed'},
    {id:'a5',type:'Call',title:'تماس اولیه Lead',customer:'صنایع البرز',owner:'محمد رضایی',date:'دیروز، 14:10',status:'Completed'}
  ]);
  stages=['New','Qualified','Proposal','Negotiation'].map(name=>({name,items:this.opportunities().filter(o=>o.stage===name)}));
  pipelineValue=()=>this.opportunities().reduce((s,o)=>s+o.value,0); pipelineCount=()=>this.opportunities().length;
  sum=(a:number,b:Opportunity)=>a+b.value;
  activeCustomers=()=>this.customers().filter(x=>x.status==='Active').length;
  pendingActivities=()=>this.activities().filter(x=>x.status==='Pending').length;
  constructor(route:ActivatedRoute){ route.params.subscribe(p=>this.section.set(p['section']??'overview')); }
  filteredCustomers=()=>this.customers().filter(c=>(!this.query||`${c.name} ${c.company} ${c.email}`.toLowerCase().includes(this.query.toLowerCase()))&&(!this.statusFilter||c.status===this.statusFilter));
  filteredLeads=()=>this.leads().filter(l=>(!this.query||`${l.name} ${l.company}`.toLowerCase().includes(this.query.toLowerCase()))&&(!this.stageFilter||l.stage===this.stageFilter));
  filteredOpportunities=()=>this.opportunities().filter(o=>!this.query||`${o.title} ${o.company}`.toLowerCase().includes(this.query.toLowerCase()));
  filteredActivities=()=>this.activities().filter(a=>(!this.query||`${a.title} ${a.customer}`.toLowerCase().includes(this.query.toLowerCase()))&&(!this.activityFilter||a.type===this.activityFilter));
  initials(n:string){return n.split(' ').map(x=>x[0]).join('').slice(0,2)}
  formatMoney(v:number){return new Intl.NumberFormat('fa-IR',{notation:'compact',maximumFractionDigits:1}).format(v)+' تومان'}
  actionLabel(){return this.section()==='customers'?'مشتری جدید':this.section()==='leads'?'Lead جدید':this.section()==='opportunities'?'فرصت جدید':'فعالیت جدید'}
  refresh(){this.query='';}
  modal=false;
  createRecord(v:{title:string;code:string;description:string}){this.modal=false; if(this.section()==='customers') this.customers.update(x=>[{id:'c'+Date.now(),name:v.title,company:v.code||'شرکت جدید',email:'new@ashkan.local',phone:'-',type:'Business',status:'Active',value:0},...x]);}
}
