import { Injectable, signal } from '@angular/core';

export type ApiStatus = 'healthy' | 'degraded' | 'offline';
export interface ApiEndpoint { id:string; name:string; method:'GET'|'POST'|'PUT'|'PATCH'|'DELETE'; path:string; module:string; status:ApiStatus; latency:number; lastChecked:string; }
export interface WebhookEvent { id:string; event:string; source:string; status:'delivered'|'pending'|'failed'; attempts:number; createdAt:string; }

@Injectable({providedIn:'root'})
export class ApiGatewayService {
  readonly endpoints = signal<ApiEndpoint[]>([
    {id:'api-1',name:'Dashboard KPIs',method:'GET',path:'/api/v1/dashboard/kpis',module:'Dashboard',status:'healthy',latency:86,lastChecked:new Date().toISOString()},
    {id:'api-2',name:'Sales Orders',method:'GET',path:'/api/v1/sales/orders',module:'Sales',status:'healthy',latency:112,lastChecked:new Date().toISOString()},
    {id:'api-3',name:'Create Purchase Request',method:'POST',path:'/api/v1/purchasing/requests',module:'Purchasing',status:'degraded',latency:428,lastChecked:new Date().toISOString()},
    {id:'api-4',name:'AI Insights',method:'POST',path:'/api/v1/ai/insights',module:'AI',status:'healthy',latency:241,lastChecked:new Date().toISOString()}
  ]);
  readonly webhooks = signal<WebhookEvent[]>([
    {id:'wh-1001',event:'inventory.low_stock',source:'Inventory',status:'delivered',attempts:1,createdAt:new Date(Date.now()-8*60000).toISOString()},
    {id:'wh-1002',event:'invoice.created',source:'Accounting',status:'delivered',attempts:1,createdAt:new Date(Date.now()-22*60000).toISOString()},
    {id:'wh-1003',event:'ai.action.approval_required',source:'AI',status:'pending',attempts:0,createdAt:new Date(Date.now()-31*60000).toISOString()}
  ]);
  readonly health = signal<ApiStatus>('healthy');

  checkHealth(): void {
    const degraded = this.endpoints().filter(e => e.status === 'degraded').length;
    this.health.set(degraded ? 'degraded' : 'healthy');
    this.endpoints.update(items => items.map(e => ({...e,lastChecked:new Date().toISOString()})));
  }
  retryWebhook(id:string): void {
    this.webhooks.update(items => items.map(w => w.id===id ? {...w,status:'delivered',attempts:w.attempts+1} : w));
  }
  addWebhook(event:string, source:string): void {
    this.webhooks.update(items => [{id:`wh-${Date.now()}`,event,source,status:'pending',attempts:0,createdAt:new Date().toISOString()},...items]);
  }
}
