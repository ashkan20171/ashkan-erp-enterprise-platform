import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BackendApiService } from '../../core/services/backend-api.service';

@Component({ selector: 'app-ai-resilience', standalone: true, imports: [CommonModule, FormsModule], templateUrl: './ai-resilience.component.html', styleUrls: ['./ai-resilience.component.scss'] })
export class AiResilienceComponent {
  overview: any = {}; policies: any[] = []; experiments: any[] = []; drills: any[] = []; regions: any[] = [];
  message = ''; busy = false; selectedExperiment: any = null;
  policy: any = { name: 'Global Resilience Guardrail', allowed_faults: ['region_unavailable', 'latency_injection', 'error_injection', 'capacity_reduction'], allowed_region_ids: [], max_intensity: 25, max_blast_radius: 10, require_approval: true, rto_target_seconds: 300, rpo_target_seconds: 60 };
  experiment: any = { policy_id: '', name: 'Regional failover readiness drill', fault_type: 'region_unavailable', target_region_id: '', intensity: 15, duration_seconds: 60, blast_radius: 5 };
  constructor(private api: BackendApiService) { this.refresh(); }
  refresh() {
    this.api.get<any>('/ai-resilience/overview').subscribe({ next: x => this.overview = x });
    this.api.get<any[]>('/ai-resilience/policies').subscribe({ next: x => { this.policies = x; if (!this.experiment.policy_id && x.length) this.experiment.policy_id = x[0].id; } });
    this.api.get<any[]>('/ai-resilience/experiments').subscribe({ next: x => this.experiments = x });
    this.api.get<any[]>('/ai-resilience/drills').subscribe({ next: x => this.drills = x });
    this.api.get<any[]>('/ai-global-traffic/regions').subscribe({ next: x => { this.regions = x; if (!this.experiment.target_region_id && x.length) this.experiment.target_region_id = x[0].id; } });
  }
  savePolicy() { this.busy = true; this.api.post('/ai-resilience/policies', this.policy).subscribe({ next: () => { this.message = 'سیاست با موفقیت ذخیره شد.'; this.busy = false; this.refresh(); }, error: e => { this.message = e?.error?.detail || 'ذخیره سیاست ناموفق بود'; this.busy = false; } }); }
  createExperiment() { this.busy = true; this.api.post('/ai-resilience/experiments', this.experiment).subscribe({ next: () => { this.message = 'آزمایش با موفقیت ایجاد شد.'; this.busy = false; this.refresh(); }, error: e => { this.message = e?.error?.detail || 'ایجاد آزمایش ناموفق بود'; this.busy = false; } }); }
  simulate(x: any) { this.busy = true; this.api.post(`/ai-resilience/experiments/${x.id}/simulate`, {}).subscribe({ next: r => { this.selectedExperiment = r; this.message = 'شبیه‌سازی با موفقیت انجام شد.'; this.busy = false; this.refresh(); }, error: e => { this.message = e?.error?.detail || 'شبیه‌سازی ناموفق بود'; this.busy = false; } }); }
  execute(x: any) { if (!confirm('این اقدام فقط یک تمرین شبیه‌سازی‌شده ثبت می‌کند و هیچ تغییری در زیرساخت واقعی ایجاد نمی‌کند. ادامه می‌دهید؟')) return; this.busy = true; this.api.post(`/ai-resilience/experiments/${x.id}/execute`, { approved: true }).subscribe({ next: r => { this.selectedExperiment = r; this.message = 'تمرین کنترل‌شده ثبت شد.'; this.busy = false; this.refresh(); }, error: e => { this.message = e?.error?.detail || 'اجرای تمرین ناموفق بود'; this.busy = false; } }); }
  abort(x: any) { this.api.post(`/ai-resilience/experiments/${x.id}/abort`, {}).subscribe({ next: () => { this.message = 'آزمایش متوقف شد.'; this.refresh(); }, error: e => this.message = e?.error?.detail || 'توقف آزمایش ناموفق بود' }); }
  toggleFault(fault: string, checked: boolean) { this.policy.allowed_faults = checked ? [...this.policy.allowed_faults, fault] : this.policy.allowed_faults.filter((x: string) => x !== fault); }
  labelFault(fault: string) { return ({ region_unavailable: 'از دسترس خارج شدن Region', latency_injection: 'تزریق تأخیر', error_injection: 'تزریق خطا', capacity_reduction: 'کاهش ظرفیت' } as any)[fault] || fault; }
}
