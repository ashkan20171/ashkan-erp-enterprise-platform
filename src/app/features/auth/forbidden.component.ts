import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
@Component({standalone:true,imports:[RouterLink],template:`<div style="min-height:70vh;display:grid;place-items:center;text-align:center;padding:40px"><div><div style="font-size:64px">403</div><h1>Access denied</h1><p>You don't have permission to view this resource.</p><a routerLink="/">Return to dashboard</a></div></div>`})
export class ForbiddenComponent {}
