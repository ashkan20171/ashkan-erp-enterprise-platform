import { Injectable, signal } from '@angular/core';
import { Router } from '@angular/router';
import { AuthSession, User } from '../models/auth.model';
import { PermissionService } from './permission.service';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly sessionKey = 'ashkanerp.session';
  readonly authenticated = signal(this.hasValidSession());

  constructor(private readonly router: Router, private readonly permissionService: PermissionService) {}

  login(username: string, password: string): boolean {
    const user = this.permissionService.findUserByUsername(username);
    if (!user || !this.permissionService.verifyPassword(username, password)) return false;

    const sessionUser: User = { ...user, lastLogin: new Date().toISOString() };
    const session: AuthSession = { accessToken: `dev-${crypto.randomUUID()}`, userId: sessionUser.id, expiresAt: Date.now() + 8 * 60 * 60 * 1000 };
    localStorage.setItem(this.sessionKey, JSON.stringify(session));
    this.permissionService.setCurrentUser(sessionUser);
    this.authenticated.set(true);
    return true;
  }

  logout(): void {
    localStorage.removeItem(this.sessionKey);
    this.authenticated.set(false);
    this.router.navigate(['/login']);
  }

  getToken(): string | null { return this.readSession()?.accessToken ?? null; }

  private readSession(): AuthSession | null {
    try { return JSON.parse(localStorage.getItem(this.sessionKey) ?? 'null') as AuthSession | null; } catch { return null; }
  }
  private hasValidSession(): boolean {
    const session = this.readSession();
    return !!session && session.expiresAt > Date.now();
  }
}
