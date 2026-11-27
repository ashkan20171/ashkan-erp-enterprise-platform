import { Component, computed, inject } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AuditService } from './audit.service';

@Component({
  selector:'ash-audit', standalone:true, imports:[CommonModule, FormsModule, DatePipe],
  templateUrl:'./audit.component.html', styleUrls:['./audit.component.scss']
})
export class AuditComponent {
  private readonly service=inject(AuditService);
  readonly events=this.service.events; readonly notifications=this.service.notifications;
  query=''; level='';
  get filtered(){ const q=this.query.trim().toLowerCase(); return this.events().filter(e=>(!q || `${e.actor} ${e.action} ${e.module} ${e.detail}`.toLowerCase().includes(q)) && (!this.level || e.level===this.level)); }
  unread=()=>this.service.unreadCount();
  markRead(id:string){this.service.markRead(id)}
  markAllRead(){this.service.markAllRead()}
}
