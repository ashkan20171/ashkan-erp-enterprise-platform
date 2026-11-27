export interface Permission {
  id: string;
  module: string;
  action: 'view' | 'create' | 'edit' | 'delete' | 'approve' | 'export';
  label: string;
}

export interface Role {
  id: string;
  name: string;
  description: string;
  permissionIds: string[];
  active: boolean;
}

export interface User {
  id: string;
  fullName: string;
  email: string;
  username: string;
  roleIds: string[];
  active: boolean;
  lastLogin?: string;
}

export interface AuthSession {
  accessToken: string;
  userId: string;
  expiresAt: number;
}
