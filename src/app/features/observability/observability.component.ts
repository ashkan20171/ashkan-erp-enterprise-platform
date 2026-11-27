import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit, inject } from '@angular/core';
import { BackendApiService } from '../../core/services/backend-api.service';
interface RequestMetric { method:string; path:string; status:number; duration_ms:number; timestamp:string; }
interface Overview { application:{status:string;uptime_seconds:number;requests_total:number;errors_total:number;error_rate_percent:number;average_response_ms:number;p95_response_ms:number;recent_requests:RequestMetric[];slow_requests:RequestMetric[]}; database:{status:string;response_ms:number;checked_at:string}; alerts:{severity:string;title:string;detail:string}[]; checked_at:string; }
@Component({selector:'app-observability',standalone:true,imports:[CommonModule],templateUrl:'./observability.component.html',styleUrls:['./observability.component.scss']})
export class ObservabilityComponent implements OnInit,OnDestroy {
 private api=inject(BackendApiService); data:Overview|null=null; error=''; loading=false; private timer?:ReturnType<typeof setInterval>;
 ngOnInit(){this.refresh();this.timer=setInterval(()=>this.refresh(),30000);}
 ngOnDestroy(){if(this.timer)clearInterval(this.timer);}
 refresh(){if(this.loading)return;this.loading=true;this.api.get<Overview>('/observability/overview').subscribe({next:v=>{this.data=v;this.error='';this.loading=false;},error:e=>{this.error=e?.error?.detail||'دریافت اطلاعات مانیتورینگ ناموفق بود';this.loading=false;}});}
 duration(seconds:number){const h=Math.floor(seconds/3600),m=Math.floor(seconds%3600/60),s=seconds%60;return `${h}h ${m}m ${s}s`;}
}
