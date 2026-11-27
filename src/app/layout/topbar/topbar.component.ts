import { Component, inject, Output, EventEmitter } from '@angular/core';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { LanguageService } from '../../core/services/language.service';
@Component({selector:'ash-topbar',standalone:true,imports:[RouterLink],template:`<header class="topbar"><div class="title"><button class="menu" (click)="toggle.emit()">☰</button><div><span>Workspace</span><strong>AshkanERP</strong></div></div><div class="actions"><button class="lang-switch" type="button" (click)="language.toggle()" [attr.aria-label]="language.language() === 'fa' ? 'English' : 'فارسی'">{{language.language() === 'fa' ? 'EN' : 'FA'}}</button><a class="icon" routerLink="/ai" title="دستیار هوشمند">✦</a><a class="icon" routerLink="/audit" title="اعلان‌ها">♧</a><button class="avatar" (click)="logout()">AA</button></div></header>`,styleUrls:['./topbar.component.scss']})
export class TopbarComponent { @Output() toggle=new EventEmitter<void>(); private readonly auth=inject(AuthService); readonly language=inject(LanguageService); logout(){this.auth.logout();} }
