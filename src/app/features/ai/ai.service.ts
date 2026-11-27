import { Injectable, signal } from '@angular/core';

export interface AiMessage { id:string; role:'user'|'assistant'; text:string; time:string; }
export interface AiInsight { id:string; title:string; detail:string; severity:'high'|'medium'|'low'; module:string; action:string; resolved:boolean; }
export interface AiForecast { id:string; metric:string; current:string; forecast:string; confidence:number; direction:'up'|'down'|'stable'; explanation:string; }
export interface AiAnomaly { id:string; module:string; title:string; detail:string; score:number; status:'new'|'reviewed'; }
export interface AiActionPlan { id:string; title:string; module:string; impact:'زیاد'|'متوسط'|'کم'; owner:string; due:string; status:'پیشنهاد شده'|'تأیید شده'|'انجام شد'; }

@Injectable({providedIn:'root'})
export class AiService {
  readonly messages=signal<AiMessage[]>([
    {id:'m-1',role:'assistant',text:'سلام! من دستیار هوشمند AshkanERP هستم. می‌توانم فروش، موجودی، مالی، منابع انسانی، پروژه‌ها و ریسک‌های عملیاتی را تحلیل کنم.',time:'اکنون'},
    {id:'m-2',role:'assistant',text:'در این فاز علاوه بر گفتگو، پیش‌بینی KPI، کشف ناهنجاری و برنامه اقدام هوشمند نیز در اختیار شماست.',time:'اکنون'}
  ]);
  readonly insights=signal<AiInsight[]>([
    {id:'i-1',title:'ریسک کمبود موجودی',detail:'۳ قلم کالا به نقطه سفارش نزدیک شده‌اند و ادامه روند مصرف می‌تواند باعث توقف فروش شود.',severity:'high',module:'انبار',action:'بررسی سفارش تأمین',resolved:false},
    {id:'i-2',title:'افزایش مطالبات',detail:'مطالبات سررسیدشده در این دوره رشد داشته و بهتر است وصول مشتریان پرریسک پیگیری شود.',severity:'medium',module:'حسابداری',action:'مشاهده مطالبات',resolved:false},
    {id:'i-3',title:'فرصت فروش',detail:'چند فرصت CRM ارزش بالقوه بالایی دارند اما فعالیت بعدی برای آن‌ها ثبت نشده است.',severity:'medium',module:'CRM',action:'پیگیری فرصت‌ها',resolved:false},
    {id:'i-4',title:'پروژه‌های نزدیک به موعد',detail:'۲ پروژه با پیشرفت کمتر از برنامه و موعد تحویل نزدیک شناسایی شدند.',severity:'low',module:'پروژه‌ها',action:'بررسی پروژه‌ها',resolved:false}
  ]);
  readonly forecasts=signal<AiForecast[]>([
    {id:'f-1',metric:'فروش ماه آینده',current:'۲.۸ میلیارد',forecast:'۳.۲ میلیارد',confidence:84,direction:'up',explanation:'بر اساس روند سه دوره اخیر و فرصت‌های باز CRM.'},
    {id:'f-2',metric:'مصرف موجودی',current:'۱,۲۴۰ واحد',forecast:'۱,۴۸۰ واحد',confidence:79,direction:'up',explanation:'افزایش تقاضا در اقلام پرفروش احتمال کمبود را بالا می‌برد.'},
    {id:'f-3',metric:'مطالبات سررسیدشده',current:'۶۴۰ میلیون',forecast:'۷۲۰ میلیون',confidence:76,direction:'up',explanation:'روند وصول از رشد فروش عقب‌تر است و نیاز به پیگیری دارد.'},
    {id:'f-4',metric:'هزینه پروژه‌ها',current:'۱.۱ میلیارد',forecast:'۱.۰ میلیارد',confidence:71,direction:'down',explanation:'با کنترل منابع و تکمیل پروژه‌های نزدیک به موعد، هزینه پیش‌بینی‌شده کاهش می‌یابد.'}
  ]);
  readonly anomalies=signal<AiAnomaly[]>([
    {id:'a-1',module:'حسابداری',title:'افزایش غیرعادی مبلغ پرداخت',detail:'یک پرداخت ۲.۷ برابر میانگین ۳۰ روز اخیر شناسایی شده است.',score:91,status:'new'},
    {id:'a-2',module:'انبار',title:'مصرف غیرعادی یک قلم',detail:'خروج یک کالا در یک بازه کوتاه از الگوی معمول فاصله دارد.',score:83,status:'new'},
    {id:'a-3',module:'فروش',title:'افت نرخ تبدیل فرصت‌ها',detail:'نرخ تبدیل فرصت‌های جدید در دو هفته اخیر کاهش محسوسی داشته است.',score:74,status:'new'}
  ]);
  readonly actionPlans=signal<AiActionPlan[]>([
    {id:'p-1',title:'ایجاد سفارش تأمین برای اقلام بحرانی',module:'انبار',impact:'زیاد',owner:'مدیر خرید',due:'امروز',status:'پیشنهاد شده'},
    {id:'p-2',title:'پیگیری ۵ مشتری دارای بدهی سررسیدشده',module:'حسابداری',impact:'زیاد',owner:'کارشناس وصول',due:'امروز',status:'پیشنهاد شده'},
    {id:'p-3',title:'بازبینی فرصت‌های فروش با احتمال بالای برد',module:'CRM',impact:'متوسط',owner:'مدیر فروش',due:'فردا',status:'تأیید شده'}
  ]);
  readonly provider=signal<'Local AI'|'OpenAI'|'Azure OpenAI'|'مدل سازمانی'>('Local AI');
  readonly lastRun=signal('امروز، ۰۸:۴۵');

  ask(question:string):string {
    const q=question.trim().toLowerCase();
    let answer='بر اساس داده‌های فعلی AshkanERP، برای این درخواست شاخص مشخصی پیدا نکردم. درباره فروش، موجودی، مطالبات، خرید، منابع انسانی، پروژه‌ها، پیش‌بینی یا ناهنجاری سؤال کنید.';
    if(q.includes('فروش')||q.includes('sales')) answer='تحلیل فروش: روند فروش مثبت است، اما تمرکز درآمد روی چند مشتری بالاست. پیش‌بینی AI برای ماه آینده رشد حدود ۱۴٪ را با اطمینان ۸۴٪ نشان می‌دهد.';
    else if(q.includes('موجودی')||q.includes('انبار')||q.includes('stock')) answer='تحلیل موجودی: مصرف پیش‌بینی‌شده ماه آینده حدود ۱۹٪ بیشتر است. اقلام نزدیک نقطه سفارش باید در اولویت تأمین قرار بگیرند.';
    else if(q.includes('مطالبات')||q.includes('دریافت')||q.includes('receivable')) answer='تحلیل مطالبات: روند مطالبات سررسیدشده صعودی است. پیشنهاد می‌شود مشتریان پرریسک بر اساس مبلغ، قدمت بدهی و سابقه تأخیر اولویت‌بندی شوند.';
    else if(q.includes('خرید')||q.includes('supplier')) answer='تحلیل خرید: سفارش‌های تأمین را با پیش‌بینی مصرف و زمان تحویل تطبیق دهید. خرید فوری را از خرید برنامه‌ریزی‌شده جدا کنید.';
    else if(q.includes('پروژه')||q.includes('task')) answer='تحلیل پروژه: پروژه‌هایی که پیشرفت واقعی از برنامه عقب‌تر است، اولویت مدیریتی دارند. هزینه پیش‌بینی‌شده پروژه‌ها در مجموع کمی کاهشی است.';
    else if(q.includes('ریسک')||q.includes('امروز')||q.includes('risk')) answer='سه ریسک مهم: کمبود موجودی، رشد مطالبات سررسیدشده و یک ناهنجاری مالی با امتیاز ۹۱٪. پیشنهادهای اقدام در تب «برنامه اقدام» آماده شده‌اند.';
    else if(q.includes('پیش‌بینی')||q.includes('forecast')) answer='پیش‌بینی AI آماده است: فروش ماه آینده ۳.۲ میلیارد، مصرف موجودی ۱,۴۸۰ واحد، مطالبات سررسیدشده ۷۲۰ میلیون و هزینه پروژه‌ها ۱.۰ میلیارد برآورد شده است.';
    else if(q.includes('ناهنجاری')||q.includes('anomaly')) answer='۳ ناهنجاری فعال شناسایی شده‌اند. مهم‌ترین مورد مربوط به یک پرداخت غیرعادی با امتیاز ۹۱٪ است و بهتر است قبل از تأیید نهایی بررسی شود.';
    else if(q.includes('خلاصه')||q.includes('summary')||q.includes('مدیریت')) answer='خلاصه مدیریتی: فروش رو به رشد است؛ فشار اصلی روی موجودی و وصول مطالبات قرار دارد و یک ناهنجاری مالی مهم نیازمند بررسی است.';
    this.messages.update(list=>[...list,{id:`m-${Date.now()}`,role:'user',text:question.trim(),time:'اکنون'},{id:`m-${Date.now()}-a`,role:'assistant',text:answer,time:'اکنون'}]);
    return answer;
  }
  resolveInsight(id:string){this.insights.update(list=>list.map(x=>x.id===id?{...x,resolved:true}:x));}
  reviewAnomaly(id:string){this.anomalies.update(list=>list.map(x=>x.id===id?{...x,status:'reviewed'}:x));}
  approvePlan(id:string){this.actionPlans.update(list=>list.map(x=>x.id===id?{...x,status:'تأیید شده'}:x));}
  completePlan(id:string){this.actionPlans.update(list=>list.map(x=>x.id===id?{...x,status:'انجام شد'}:x));}
  setProvider(value:'Local AI'|'OpenAI'|'Azure OpenAI'|'مدل سازمانی'){this.provider.set(value);}
  refresh(){this.lastRun.set('همین حالا');}
  unresolvedCount(){return this.insights().filter(x=>!x.resolved).length;}
  anomalyCount(){return this.anomalies().filter(x=>x.status==='new').length;}
  pendingPlans(){return this.actionPlans().filter(x=>x.status!=='انجام شد').length;}
}
