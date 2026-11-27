import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SettingsService } from './settings.service';

@Component({
  selector:'ash-settings', standalone:true, imports:[CommonModule,FormsModule],
  templateUrl:'./settings.component.html', styleUrls:['./settings.component.scss']
})
export class SettingsComponent {
  private service=inject(SettingsService);
  settings=this.service.getSettings(); integrations=this.service.getIntegrations();
  active='general'; saved=false;
  tabs=[['general','عمومی'],['security','امنیت'],['notifications','اعلان‌ها'],['integrations','یکپارچه‌سازی'],['audit','ثبت رویدادها']];
  save(){this.saved=true; setTimeout(()=>this.saved=false,2200);}
}
