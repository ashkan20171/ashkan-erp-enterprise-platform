import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, ActivatedRoute } from '@angular/router';
import { ActionModalComponent } from '../../shared/ui/action-modal/action-modal.component';
import { WorkflowService } from './workflow.service';

@Component({selector:'ash-workflow',standalone:true,imports:[RouterLink,RouterLinkActive,ActionModalComponent],templateUrl:'./workflow.component.html',styleUrl:'./workflow.component.scss'})
export class WorkflowComponent {
  readonly data=inject(WorkflowService); readonly active=signal('overview'); readonly modal=signal(false);
  readonly pending=computed(()=>this.data.items().filter(x=>x.status==='در انتظار').length);
  constructor(route:ActivatedRoute){route.params.subscribe(p=>this.active.set(p['section']??'overview'));}
  open(){this.modal.set(true)} close(){this.modal.set(false)} submit(v:{title:string;code:string;description:string}){this.data.add(v.title,v.code);this.close()}
}
