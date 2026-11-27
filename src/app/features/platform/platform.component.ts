import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { ApiGatewayService } from '../../core/services/api-gateway.service';
import { JobQueueService } from '../../core/services/job-queue.service';

@Component({
  selector:'ash-platform', standalone:true, imports:[CommonModule],
  templateUrl:'./platform.component.html', styleUrls:['./platform.component.scss']
})
export class PlatformComponent {
  readonly api=inject(ApiGatewayService); readonly jobs=inject(JobQueueService);
  tab:'overview'|'api'|'webhooks'|'jobs'='overview'; message='';
  get healthyApis(){return this.api.endpoints().filter(e=>e.status==='healthy').length;}
  get pendingWebhooks(){return this.api.webhooks().filter(w=>w.status!=='delivered').length;}
  get activeJobs(){return this.jobs.jobs().filter(j=>j.status==='running'||j.status==='queued').length;}
  checkHealth(){this.api.checkHealth();this.message='وضعیت سرویس‌ها به‌روزرسانی شد.';}
  retryWebhook(id:string){this.api.retryWebhook(id);this.message='Webhook با موفقیت برای ارسال مجدد ثبت شد.';}
  retryJob(id:string){this.jobs.retry(id);this.message='Job برای اجرای مجدد در صف قرار گرفت.';}
  enqueue(){this.jobs.enqueue('تولید خلاصه مدیریتی AI','ai');this.message='Job جدید در صف AI قرار گرفت.';}
}
