import { Injectable, signal } from '@angular/core';

export type ThemeMode = 'light' | 'dark';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  readonly mode = signal<ThemeMode>('light');

  constructor() {
    const saved = localStorage.getItem('ashkan-theme') as ThemeMode | null;
    this.setMode(saved ?? 'light');
  }

  toggle(): void { this.setMode(this.mode() === 'light' ? 'dark' : 'light'); }

  setMode(mode: ThemeMode): void {
    this.mode.set(mode);
    document.documentElement.dataset['theme'] = mode;
    localStorage.setItem('ashkan-theme', mode);
  }
}
