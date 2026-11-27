import { Component, computed, signal } from '@angular/core';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';

interface KpiCard { title: string; value: string; delta: string; trend: 'up' | 'down'; icon: string; tone: string; }
interface Activity { icon: string; title: string; meta: string; time: string; }
interface ServiceStatus { name: string; status: string; latency: string; }

@Component({
  selector: 'ash-dashboard',
  standalone: true,
  imports: [ActionModalComponent],
  template: `
    <section class="dashboard-head"><ash-action-modal [open]="modal()" title="عملیات جدید" description="یک عملیات سریع در ERP ایجاد کنید." (close)="modal.set(false)" (submitted)="createAction($event)"/>
      <div>
        <span class="eyebrow">ASHKANERP • EXECUTIVE OVERVIEW</span>
        <h1>سلام، اشکان 👋</h1>
        <p>تصمیم‌های مهم کسب‌وکار را با یک نگاه دنبال کنید.</p>
      </div>
      <div class="head-actions">
        <button class="secondary-btn" type="button" (click)="refresh()">↻ بروزرسانی</button>
        <button class="secondary-btn" type="button">↗ خروجی گزارش</button>
        <button class="primary-btn" type="button" (click)="modal.set(true)">＋ عملیات جدید</button>
      </div>
    </section>

    <section class="dashboard-toolbar" aria-label="Dashboard filters">
      <div class="range-tabs">
        @for (range of ranges; track range.key) {
          <button type="button" [class.active]="selectedRange() === range.key" (click)="selectedRange.set(range.key)">{{ range.label }}</button>
        }
      </div>
      <div class="updated">آخرین بروزرسانی: {{ lastUpdated() }}</div>
    </section>

    <section class="stat-grid">
      @for (card of stats; track card.title) {
        <article class="stat-card">
          <div class="stat-top"><div class="stat-icon" [attr.data-tone]="card.tone">{{ card.icon }}</div><span class="more">•••</span></div>
          <div class="stat-title">{{ card.title }}</div>
          <div class="stat-value">{{ card.value }}</div>
          <div class="stat-foot"><span class="delta" [class.down]="card.trend === 'down'">{{ card.delta }}</span><span>نسبت به دوره قبل</span></div>
        </article>
      }
    </section>

    <section class="content-grid">
      <article class="panel revenue-panel">
        <div class="panel-head">
          <div><h2>درآمد، هزینه و سود</h2><p>روند عملکرد مالی در {{ selectedRangeLabel() }}</p></div>
          <div class="legend"><span><i class="revenue-dot"></i>درآمد</span><span><i class="expense-dot"></i>هزینه</span></div>
        </div>
        <div class="chart-wrap">
          <div class="chart-y"><span>۴۰۰M</span><span>۳۰۰M</span><span>۲۰۰M</span><span>۱۰۰M</span><span>۰</span></div>
          <div class="chart-body">
            <div class="grid-lines"><i></i><i></i><i></i><i></i><i></i></div>
            <svg viewBox="0 0 760 240" preserveAspectRatio="none" aria-label="Revenue and expense chart">
              <defs>
                <linearGradient id="revenueFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#6666d8" stop-opacity=".24"/><stop offset="1" stop-color="#6666d8" stop-opacity="0"/></linearGradient>
              </defs>
              <path d="M0,185 C75,165 92,130 155,144 S230,170 290,122 S365,92 425,110 S500,58 558,78 S635,48 690,62 S730,34 760,28 L760,240 L0,240 Z" fill="url(#revenueFill)"/>
              <path d="M0,185 C75,165 92,130 155,144 S230,170 290,122 S365,92 425,110 S500,58 558,78 S635,48 690,62 S730,34 760,28" fill="none" stroke="#6666d8" stroke-width="4" stroke-linecap="round"/>
              <path d="M0,205 C70,190 110,176 155,185 S235,205 290,172 S370,145 425,158 S505,118 558,132 S635,108 690,120 S730,94 760,86" fill="none" stroke="#e59a50" stroke-width="3" stroke-linecap="round" stroke-dasharray="7 7"/>
            </svg>
            <div class="chart-x"><span>خرداد</span><span>تیر</span><span>مرداد</span><span>شهریور</span><span>مهر</span><span>آبان</span></div>
          </div>
        </div>
      </article>

      <article class="panel target-panel">
        <div class="panel-head"><div><h2>هدف فروش</h2><p>عملکرد تیم فروش</p></div><span class="badge success">+۱۸.۴٪</span></div>
        <div class="target-ring"><div><strong>۷۱٪</strong><span>۲۸۴.۶M از ۴۰۰M</span></div></div>
        <div class="target-stats"><div><span>فروش</span><strong>۲۸۴.۶M</strong></div><div><span>باقی‌مانده</span><strong>۱۱۵.۴M</strong></div></div>
        <div class="progress"><i style="width:71%"></i></div>
        <button class="outline-btn" type="button">مشاهده جزئیات هدف</button>
      </article>
    </section>

    <section class="middle-grid">
      <article class="panel activity-panel">
        <div class="panel-head"><div><h2>فعالیت‌های اخیر</h2><p>آخرین رویدادهای سیستم</p></div><button class="link-btn" type="button">مشاهده همه</button></div>
        <div class="activity-list">
          @for (activity of activities; track activity.title) {
            <div class="activity"><span class="activity-icon">{{ activity.icon }}</span><div><strong>{{ activity.title }}</strong><small>{{ activity.meta }}</small></div><time>{{ activity.time }}</time></div>
          }
        </div>
      </article>

      <article class="panel alerts-panel">
        <div class="panel-head"><div><h2>هشدارهای مهم</h2><p>مواردی که نیاز به توجه دارند</p></div><span class="alert-count">۴ مورد</span></div>
        <div class="alerts-list">
          @for (alert of alerts; track alert.title) {
            <div class="alert-item" [attr.data-level]="alert.level"><span class="alert-icon">{{ alert.icon }}</span><div><strong>{{ alert.title }}</strong><small>{{ alert.meta }}</small></div><button type="button">›</button></div>
          }
        </div>
      </article>
    </section>

    <section class="bottom-grid">
      <article class="panel quick-panel">
        <div class="panel-head"><div><h2>دسترسی سریع</h2><p>عملیات پرکاربرد</p></div></div>
        <div class="quick-grid">
          @for (item of quickActions; track item.title) {
            <button class="quick-action" type="button"><span>{{ item.icon }}</span><strong>{{ item.title }}</strong><small>{{ item.subtitle }}</small></button>
          }
        </div>
      </article>

      <article class="panel inventory-panel">
        <div class="panel-head"><div><h2>وضعیت موجودی</h2><p>انبارهای فعال</p></div><button class="link-btn" type="button">جزئیات</button></div>
        <div class="inventory-list">
          @for (warehouse of warehouses; track warehouse.name) {
            <div class="inventory-row"><div><strong>{{ warehouse.name }}</strong><small>{{ warehouse.items }} قلم کالا</small></div><div class="inventory-bar"><i [style.width.%]="warehouse.percent"></i></div><b>{{ warehouse.percent }}٪</b></div>
          }
        </div>
      </article>

      <article class="panel health-panel">
        <div class="panel-head"><div><h2>سلامت سیستم</h2><p>وضعیت سرویس‌های اصلی</p></div><span class="healthy">● پایدار</span></div>
        <div class="health-list">
          @for (service of services; track service.name) {
            <div><span><i></i>{{ service.name }}</span><b>{{ service.status }}</b><small>{{ service.latency }}</small></div>
          }
        </div>
      </article>
    </section>
  `,
  styleUrl: './dashboard.component.scss'
})
export class DashboardComponent {
  readonly selectedRange = signal('month');
  readonly modal = signal(false);
  createAction(_: {title:string;code:string;description:string}) { this.modal.set(false); }
  readonly lastUpdated = signal('اکنون');
  readonly ranges = [
    { key: 'today', label: 'امروز' }, { key: 'week', label: 'این هفته' }, { key: 'month', label: 'این ماه' }, { key: 'quarter', label: 'این فصل' }, { key: 'year', label: 'امسال' }
  ];

  readonly stats: KpiCard[] = [
    { title: 'فروش این ماه', value: '۲۸۴.۶M', delta: '+۱۲.۸٪', trend: 'up', icon: '↗', tone: 'purple' },
    { title: 'سود خالص', value: '۱۱۸.۲M', delta: '+۲۱.۸٪', trend: 'up', icon: '◈', tone: 'green' },
    { title: 'سفارش‌های جدید', value: '۱,۲۴۸', delta: '+۸.۲٪', trend: 'up', icon: '◫', tone: 'blue' },
    { title: 'مطالبات جاری', value: '۹۲.۴M', delta: '+۵.۶٪', trend: 'up', icon: '◉', tone: 'orange' }
  ];

  readonly activities: Activity[] = [
    { icon: '✓', title: 'فاکتور فروش #INV-1048 ثبت شد', meta: 'مشتری: شرکت آریا • ۴۸.۲M', time: '۲ دقیقه پیش' },
    { icon: '＋', title: 'مشتری جدید اضافه شد', meta: 'فروشگاه زنجیره‌ای سپهر', time: '۱۸ دقیقه پیش' },
    { icon: '↙', title: 'رسید انبار #GRN-0284', meta: 'انبار مرکزی • ۲۴ قلم کالا', time: '۴۲ دقیقه پیش' },
    { icon: '◉', title: 'پرداخت دریافت شد', meta: 'شرکت پارس • ۱۲.۵M', time: '۱ ساعت پیش' }
  ];

  readonly alerts = [
    { icon: '!', title: 'موجودی ۸ کالا کمتر از حد سفارش است', meta: 'انبار مرکزی • نیازمند بررسی', level: 'warning' },
    { icon: '₮', title: '۳ فاکتور از موعد پرداخت گذشته‌اند', meta: 'مجموع مطالبات: ۲۱.۸M', level: 'danger' },
    { icon: '✓', title: '۵ سفارش منتظر تأیید مدیر هستند', meta: 'واحد فروش • امروز', level: 'info' },
    { icon: '↗', title: 'هدف فروش ماهانه به ۷۱٪ رسید', meta: '۱۱۵.۴M تا هدف باقی مانده', level: 'success' }
  ];

  readonly quickActions = [
    { icon: '＋', title: 'فاکتور فروش', subtitle: 'ثبت فروش جدید' },
    { icon: '◎', title: 'مشتری جدید', subtitle: 'افزودن مشتری' },
    { icon: '▦', title: 'ورود کالا', subtitle: 'رسید انبار' },
    { icon: '◈', title: 'دریافت وجه', subtitle: 'ثبت دریافت' },
    { icon: '↗', title: 'سفارش خرید', subtitle: 'خرید جدید' },
    { icon: '▤', title: 'گزارش مالی', subtitle: 'گزارش‌گیری' }
  ];

  readonly warehouses = [
    { name: 'انبار مرکزی', items: '۲۴,۸۲۰', percent: 82 },
    { name: 'انبار فروش', items: '۱۴,۶۸۰', percent: 61 },
    { name: 'انبار شعبه غرب', items: '۸,۸۹۰', percent: 38 }
  ];

  readonly services: ServiceStatus[] = [
    { name: 'API Gateway', status: 'عملیاتی', latency: '۴۲ms' },
    { name: 'Database', status: 'عملیاتی', latency: '۱۸ms' },
    { name: 'Notification', status: 'عملیاتی', latency: '۳۱ms' }
  ];

  readonly selectedRangeLabel = computed(() => this.ranges.find(item => item.key === this.selectedRange())?.label ?? 'این ماه');

  refresh(): void {
    this.lastUpdated.set('همین الان');
    setTimeout(() => this.lastUpdated.set('چند ثانیه پیش'), 1200);
  }
}
