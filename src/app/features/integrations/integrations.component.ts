import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { IntegrationsService, AutomationRule } from './integrations.service';

@Component({selector:'ash-integrations',standalone:true,imports:[CommonModule],templateUrl:'./integrations.component.html',styleUrl:'./integrations.component.scss'})
export class IntegrationsComponent {
  readonly hub=inject(IntegrationsService);
  activeTab:'overview'|'connectors'|'automation'|'runs'='overview';
  toggle(rule:AutomationRule){this.hub.toggleRule(rule.id);}
  test(rule:AutomationRule){this.hub.testRule(rule);}
  sync(id:string){this.hub.sync(id);}
  totalRuns(){return this.hub.rules().reduce((total,rule)=>total+rule.runs,0);}
}
