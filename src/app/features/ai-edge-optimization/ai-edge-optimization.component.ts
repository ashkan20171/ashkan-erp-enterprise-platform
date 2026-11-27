import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';
@Component({selector:'app-ai-edge-optimization',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./ai-edge-optimization.component.html',styleUrls:['./ai-edge-optimization.component.scss']})
export class AiEdgeOptimizationComponent { overview:any={}; policies:any[]=[]; forecasts:any[]=[]; decisions:any[]=[]; message=''; form:any={name:'Predictive Edge Optimization',objective:'balanced',latency_weight:40,capacity_weight:30,error_weight:20,cost_weight:10,prediction_window_minutes:30,auto_apply:false};
constructor(private api:BackendApiService){this.refresh()}
refresh(){this.api.get<any>('/api/v1/ai-edge-optimization/overview').subscribe({next:x=>this.overview=x});this.api.get<any[]>('/api/v1/ai-edge-optimization/policies').subscribe({next:x=>this.policies=x});this.api.get<any[]>('/api/v1/ai-edge-optimization/forecasts').subscribe({next:x=>this.forecasts=x});this.api.get<any[]>('/api/v1/ai-edge-optimization/decisions').subscribe({next:x=>this.decisions=x})}
create(){this.api.post<any>('/api/v1/ai-edge-optimization/policies',this.form).subscribe({next:()=>{this.message='سیاست بهینه‌سازی ذخیره شد.';this.refresh()},error:e=>this.message=e?.error?.detail||'خطا'})}
forecast(){this.api.post<any[]>('/api/v1/ai-edge-optimization/forecast',{horizon_minutes:this.form.prediction_window_minutes}).subscribe({next:x=>{this.forecasts=x;this.message='پیش‌بینی ترافیک انجام شد.'},error:e=>this.message=e?.error?.detail||'خطا'})}
optimize(apply=false){this.api.post<any>('/api/v1/ai-edge-optimization/optimize',{apply}).subscribe({next:x=>{this.message=`${x.action} — ${x.target_region}`;this.refresh()},error:e=>this.message=e?.error?.detail||'خطا'})}
}
