import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { AiInsight, AiService, AiAnomaly, AiActionPlan } from './ai.service';

@Component({selector:'ash-ai',standalone:true,imports:[CommonModule,FormsModule,RouterLink],templateUrl:'./ai.component.html',styleUrl:'./ai.component.scss'})
export class AiComponent {
  readonly ai=inject(AiService);
  question='';
  activeTab:'copilot'|'insights'|'forecast'|'anomalies'|'actions'|'automation'='copilot';
  providers: Array<'Local AI'|'OpenAI'|'Azure OpenAI'|'مدل سازمانی'>=['Local AI','OpenAI','Azure OpenAI','مدل سازمانی'];
  ask(){const value=this.question.trim();if(!value)return;this.ai.ask(value);this.question='';}
  askPreset(q:string){this.ai.ask(q);this.activeTab='copilot';}
  resolve(item:AiInsight){this.ai.resolveInsight(item.id);}
  review(item:AiAnomaly){this.ai.reviewAnomaly(item.id);}
  approve(item:AiActionPlan){this.ai.approvePlan(item.id);}
  complete(item:AiActionPlan){this.ai.completePlan(item.id);}
  refresh(){this.ai.refresh();}
  insightClass(item:AiInsight){return item.severity;}
  directionIcon(direction:'up'|'down'|'stable'){return direction==='up'?'↗':direction==='down'?'↘':'→';}
}
