import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { PermissionService } from '../services/permission.service';

export const permissionGuard = (permission: string): CanActivateFn => () => {
  const permissions = inject(PermissionService);
  return permissions.can(permission) ? true : inject(Router).createUrlTree(['/forbidden']);
};
