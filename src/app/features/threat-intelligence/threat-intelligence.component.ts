import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Component({selector:'ash-threat-intelligence',standalone:true,imports:[CommonModule],templateUrl:'./threat-intelligence.component.html',styleUrls:['./threat-intelligence.component.scss']})
export class ThreatIntelligenceComponent {
  overview:any=null; signals:any[]=[]; events:any[]=[]; integrity:any=null; loading=false; error=''; success=''; tab='overview';
  constructor(private http:HttpClient){}
  ngOnInit(){this.refresh();}
  refresh(){
    this.loading=true; this.error='';
    this.http.get<any>('/api/v1/threat-intelligence/overview').subscribe({next:r=>this.overview=r,error:e=>this.error=e?.error?.detail||'دریافت وضعیت تهدید ناموفق بود.'});
    this.http.get<any[]>('/api/v1/threat-intelligence/signals').subscribe({next:r=>this.signals=r,error:e=>this.error=e?.error?.detail||'دریافت سیگنال‌ها ناموفق بود.'});
    this.http.get<any[]>('/api/v1/threat-intelligence/events').subscribe({next:r=>{this.events=r;this.loading=false},error:e=>{this.loading=false;this.error=e?.error?.detail||'دریافت رویدادها ناموفق بود.'}});
    this.http.get<any>('/api/v1/audit/integrity').subscribe({next:r=>this.integrity=r});
  }
  severityClass(value:string){return 'severity '+value;}
}
