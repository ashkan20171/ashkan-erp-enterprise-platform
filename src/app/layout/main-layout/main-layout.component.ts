import { Component, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { SidebarComponent } from '../sidebar/sidebar.component';
import { TopbarComponent } from '../topbar/topbar.component';

@Component({
  selector: 'ash-main-layout',
  standalone: true,
  imports: [RouterOutlet, SidebarComponent, TopbarComponent],
  template: `
    <div class="app-shell" [class.sidebar-collapsed]="sidebarCollapsed()">
      <aside class="sidebar-shell"><ash-sidebar [collapsed]="sidebarCollapsed()" /></aside>
      <div class="app-main">
        <ash-topbar (toggle)="sidebarCollapsed.set(!sidebarCollapsed())" />
        <main class="page-container"><router-outlet /></main>
      </div>
    </div>
  `,
  styleUrl: './main-layout.component.scss'
})
export class MainLayoutComponent {
  readonly sidebarCollapsed = signal(false);
}
