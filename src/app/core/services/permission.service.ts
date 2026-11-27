import { Injectable, computed, signal } from '@angular/core';
import { Permission, Role, User } from '../models/auth.model';

@Injectable({ providedIn: 'root' })
export class PermissionService {
  readonly permissions: Permission[] = [
    ...['dashboard'].map(module => ({ id: `${module}.view`, module, action: 'view' as const, label: 'View dashboard' })),
    ...['users', 'roles', 'permissions'].flatMap(module =>
      (['view', 'create', 'edit', 'delete'] as const).map(action => ({ id: `${module}.${action}`, module, action, label: `${action} ${module}` }))
    ),
    ...['crm', 'sales', 'purchasing', 'inventory', 'accounting', 'hr', 'projects', 'assets', 'reports', 'ai', 'integrations', 'master-data', 'security'].flatMap(module =>
      (['view', 'create', 'edit', 'delete', 'approve', 'export'] as const).map(action => ({ id: `${module}.${action}`, module, action, label: `${action} ${module}` }))
    )
  ];

  readonly roles = signal<Role[]>([
    { id: 'admin', name: 'System Administrator', description: 'Full access to every ERP capability.', permissionIds: this.permissions.map(p => p.id), active: true },
    { id: 'manager', name: 'ERP Manager', description: 'Operational access with approval capabilities.', permissionIds: this.permissions.filter(p => !['users.delete', 'roles.delete'].includes(p.id)).map(p => p.id), active: true },
    { id: 'operator', name: 'Operator', description: 'Daily operational access without destructive actions.', permissionIds: this.permissions.filter(p => ['view', 'create', 'edit'].includes(p.action)).map(p => p.id), active: true }
  ]);

  private readonly usersKey = 'ashkanerp.users';
  private readonly passwordsKey = 'ashkanerp.passwords';
  readonly users = signal<User[]>(this.loadUsers());
  private readonly passwords = signal<Record<string, string>>(this.loadPasswords());
  private readonly currentUser = signal<User>(this.users().find(u => u.id === 'u-001') ?? this.users()[0]);
  readonly currentUserInfo = computed(() => this.currentUser());
  readonly userPermissions = computed(() => new Set(this.currentUser().roleIds.flatMap(roleId => this.roles().find(r => r.id === roleId)?.permissionIds ?? [])));

  setCurrentUser(user: User): void { this.currentUser.set(user); }
  can(permissionId: string): boolean { return this.userPermissions().has(permissionId); }
  canAny(permissionIds: string[]): boolean { return permissionIds.some(id => this.can(id)); }
  canAll(permissionIds: string[]): boolean { return permissionIds.every(id => this.can(id)); }
  isAdmin(): boolean { return this.currentUser().roleIds.includes('admin'); }

  findUserByUsername(username: string): User | undefined {
    return this.users().find(u => u.username.toLowerCase() === username.trim().toLowerCase());
  }

  verifyPassword(username: string, password: string): boolean {
    const user = this.findUserByUsername(username);
    return !!user && user.active && this.passwords()[user.id] === password;
  }

  addUser(user: User, password: string): void {
    this.users.update(list => [user, ...list]);
    this.passwords.update(map => ({ ...map, [user.id]: password }));
    this.persist();
  }

  changePassword(userId: string, password: string): void {
    this.passwords.update(map => ({ ...map, [userId]: password }));
    this.persist();
  }

  private persist(): void {
    localStorage.setItem(this.usersKey, JSON.stringify(this.users()));
    localStorage.setItem(this.passwordsKey, JSON.stringify(this.passwords()));
  }

  private loadUsers(): User[] {
    const fallback: User[] = [
      { id: 'u-001', fullName: 'Ashkan Admin', email: 'admin@ashkanerp.local', username: 'admin', roleIds: ['admin'], active: true, lastLogin: new Date().toISOString() },
      { id: 'u-002', fullName: 'ERP Manager', email: 'manager@ashkanerp.local', username: 'manager', roleIds: ['manager'], active: true, lastLogin: new Date(Date.now() - 86400000).toISOString() },
      { id: 'u-003', fullName: 'Operations User', email: 'operator@ashkanerp.local', username: 'operator', roleIds: ['operator'], active: true }
    ];
    try { return JSON.parse(localStorage.getItem(this.usersKey) ?? 'null') ?? fallback; } catch { return fallback; }
  }

  private loadPasswords(): Record<string, string> {
    const fallback = { 'u-001': 'admin123', 'u-002': 'manager123', 'u-003': 'operator123' };
    try { return JSON.parse(localStorage.getItem(this.passwordsKey) ?? 'null') ?? fallback; } catch { return fallback; }
  }
}
