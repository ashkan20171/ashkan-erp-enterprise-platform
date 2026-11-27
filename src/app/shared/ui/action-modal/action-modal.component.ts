import { Component, EventEmitter, Input, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'ash-action-modal',
  standalone: true,
  imports: [FormsModule],
  template: `
    @if (open) {
      <div class="backdrop" (click)="close.emit()">
        <section class="modal" role="dialog" aria-modal="true" (click)="$event.stopPropagation()">
          <header><div><span>{{ eyebrow }}</span><h2>{{ title }}</h2><p>{{ description }}</p></div><button type="button" class="close" (click)="close.emit()">×</button></header>
          <div class="form-grid">
            @if (error) { <div class="error">{{error}}</div> }
            <label><span>عنوان</span><input [(ngModel)]="form.title" placeholder="عنوان را وارد کنید" /></label>
            <label><span>کد / مرجع</span><input [(ngModel)]="form.code" placeholder="مثلاً WF-1001" /></label>
            <label class="wide"><span>توضیحات</span><textarea [(ngModel)]="form.description" rows="4" placeholder="توضیحات عملیات..."></textarea></label>
          </div>
          <footer><button type="button" class="ghost" (click)="close.emit()">انصراف</button><button type="button" class="primary" (click)="submitForm()">ثبت و ادامه</button></footer>
        </section>
      </div>
    }
  `,
  styles: [`
    :host{position:relative;z-index:1000}.backdrop{position:fixed;inset:0;background:rgba(15,18,35,.48);backdrop-filter:blur(7px);display:grid;place-items:center;padding:20px}.modal{width:min(620px,100%);background:var(--surface-card,#fff);color:var(--text-primary,#172033);border:1px solid var(--border,#e5e7eb);border-radius:24px;box-shadow:0 30px 90px rgba(0,0,0,.22);overflow:hidden}.modal header{display:flex;justify-content:space-between;gap:20px;padding:24px;border-bottom:1px solid var(--border,#e5e7eb)}header span{font-size:10px;letter-spacing:.12em;color:var(--primary,#6557ee);font-weight:800}h2{margin:7px 0 5px;font-size:22px}p{margin:0;color:var(--text-secondary,#667085);font-size:12px}.close{border:0;background:var(--surface-soft,#f5f6fa);color:var(--text-primary);width:38px;height:38px;border-radius:12px;font-size:25px;cursor:pointer}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:24px}label{display:grid;gap:7px}label.wide{grid-column:1/-1}label span{font-size:11px;font-weight:800}input,textarea{font:inherit;border:1px solid var(--border,#dfe3ea);background:var(--surface-soft,#f8f9fc);color:var(--text-primary);border-radius:12px;padding:12px;outline:none}input:focus,textarea:focus{border-color:var(--primary,#6557ee);box-shadow:0 0 0 3px var(--primary-soft,#efedff)}footer{display:flex;justify-content:flex-end;gap:10px;padding:18px 24px;border-top:1px solid var(--border,#e5e7eb)}.error{grid-column:1/-1;padding:10px 12px;border-radius:10px;background:#fff0f0;color:#b42318;font-size:12px;font-weight:700}footer button{border:0;border-radius:11px;padding:11px 18px;font-weight:800;cursor:pointer}.ghost{background:var(--surface-soft,#f5f6fa);color:var(--text-primary)}.primary{background:var(--primary,#6557ee);color:#fff}@media(max-width:600px){.form-grid{grid-template-columns:1fr;padding:18px}label.wide{grid-column:auto}.modal header{padding:18px}footer{padding:14px 18px}}
  `]
})
export class ActionModalComponent {
  @Input() open = false;
  @Input() title = 'عملیات جدید';
  @Input() eyebrow = 'ASHKANERP';
  @Input() description = 'اطلاعات مورد نیاز را وارد کنید.';
  @Output() close = new EventEmitter<void>();
  @Output() submitted = new EventEmitter<{title:string;code:string;description:string}>();
  form = {title:'',code:'',description:''};
  error = '';
  submitForm(){
    if(!this.form.title.trim()){ this.error='لطفاً عنوان عملیات را وارد کنید.'; return; }
    this.error='';
    this.submitted.emit({...this.form});
    this.form={title:'',code:'',description:''};
  }
}
