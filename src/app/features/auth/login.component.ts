import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';

@Component({
  standalone: true,
  imports: [FormsModule],
  template: `
  <main class="auth-shell">
    <section class="brand-panel"><div class="brand-mark">A</div><p class="eyebrow">ASHKANERP</p><h1>Enterprise resource planning, beautifully organized.</h1><p>یک مرکز قدرتمند برای مدیریت فروش، مالی، منابع انسانی، انبار و عملیات.</p></section>
    <section class="login-card"><div class="logo">Ashkan<span>ERP</span></div><h2>Welcome back</h2><p class="muted">Sign in to continue to your workspace.</p>
      <form (ngSubmit)="submit()">
        <label>Username<input [(ngModel)]="username" name="username" autocomplete="username" placeholder="admin"></label>
        <label>Password<input [(ngModel)]="password" name="password" type="password" autocomplete="current-password" placeholder="••••••••"></label>
        @if (error()) { <div class="error">{{ error() }}</div> }
        <button type="submit">Sign in <span>→</span></button>
      </form>
      <div class="hint"><b>Demo accounts</b><br>admin / admin123 &nbsp;·&nbsp; manager / manager123</div>
    </section>
  </main>`,
  styles: [`
    :host{display:block;min-height:100vh}.auth-shell{min-height:100vh;display:grid;grid-template-columns:1.1fr .9fr;background:linear-gradient(135deg,#f6f8ff,#eef4ff)}.brand-panel{padding:clamp(40px,8vw,120px);background:radial-gradient(circle at 20% 20%,#6d5dfc 0,transparent 35%),linear-gradient(145deg,#171a34,#252957);color:#fff;display:flex;flex-direction:column;justify-content:center}.brand-mark{width:72px;height:72px;border-radius:22px;display:grid;place-items:center;background:#fff;color:#5b4de7;font-size:38px;font-weight:900;box-shadow:0 20px 50px #0004}.eyebrow{letter-spacing:.2em;font-size:12px;margin:28px 0 10px;opacity:.7}.brand-panel h1{font-size:clamp(38px,5vw,68px);line-height:1.02;max-width:720px;margin:0 0 24px}.brand-panel p:last-child{max-width:560px;line-height:1.9;color:#dce0ff}.login-card{width:min(470px,calc(100% - 48px));margin:auto;padding:48px;background:#fff;border-radius:28px;box-shadow:0 25px 80px #28315a18}.logo{font-size:25px;font-weight:900}.logo span{color:#6557ee}.login-card h2{font-size:34px;margin:46px 0 8px}.muted{color:#7b8198}.login-card form{display:grid;gap:20px;margin-top:30px}.login-card label{display:grid;gap:8px;font-weight:700;font-size:13px;color:#444b61}.login-card input{border:1px solid #e4e7f0;border-radius:14px;padding:15px 16px;font:inherit;outline:none;transition:.2s}.login-card input:focus{border-color:#6557ee;box-shadow:0 0 0 4px #6557ee14}.login-card button{border:0;border-radius:14px;padding:16px;background:#6557ee;color:#fff;font-weight:800;font-size:15px;cursor:pointer;box-shadow:0 12px 25px #6557ee35}.login-card button span{float:right}.error{padding:12px 14px;border-radius:12px;background:#fff0f0;color:#c53b4a;font-size:13px}.hint{margin-top:25px;padding:14px;border-radius:14px;background:#f7f7fb;color:#6e7489;font-size:12px;line-height:1.8}@media(max-width:850px){.auth-shell{grid-template-columns:1fr}.brand-panel{display:none}}
  `]
})
export class LoginComponent {
  private readonly auth = inject(AuthService); private readonly router = inject(Router);
  username='admin'; password=''; readonly error=signal('');
  submit(): void { if (this.auth.login(this.username.trim(), this.password)) this.router.navigate(['/']); else this.error.set('نام کاربری یا رمز عبور صحیح نیست.'); }
}
