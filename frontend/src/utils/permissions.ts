export enum Role {
  ADMIN = 'admin',
  TEACHER = 'teacher',
  STUDENT = 'student'
}

export enum Module {
  FINANCE = 'finance',
  USERS = 'users',
  LABORATORIES = 'laboratories',
  DEVICES = 'devices',
  RESERVATIONS = 'reservations',
  EXPERIMENTS = 'experiments',
  ATTENDANCE = 'attendance',
  MAINTENANCE = 'maintenance',
  PAPERS = 'papers'
}

export enum Permission {
  VIEW = 'view',
  CREATE = 'create',
  EDIT = 'edit',
  DELETE = 'delete',
  EXPORT = 'export',
  APPROVE = 'approve'
}

export interface RolePermissions {
  [key: string]: {
    [key: string]: Permission[]
  }
}

export const ROLE_PERMISSIONS: RolePermissions = {
  [Role.ADMIN]: {
    [Module.FINANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT],
    [Module.USERS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.LABORATORIES]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.DEVICES]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.RESERVATIONS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.APPROVE],
    [Module.EXPERIMENTS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.ATTENDANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT],
    [Module.MAINTENANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.PAPERS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE]
  },
  [Role.TEACHER]: {
    [Module.FINANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT],
    [Module.USERS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT],
    [Module.LABORATORIES]: [Permission.VIEW, Permission.CREATE, Permission.EDIT],
    [Module.DEVICES]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.RESERVATIONS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.APPROVE],
    [Module.EXPERIMENTS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.ATTENDANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.EXPORT],
    [Module.MAINTENANCE]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE],
    [Module.PAPERS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE]
  },
  [Role.STUDENT]: {
    [Module.FINANCE]: [Permission.VIEW],
    [Module.USERS]: [Permission.VIEW],
    [Module.LABORATORIES]: [Permission.VIEW],
    [Module.DEVICES]: [Permission.VIEW],
    [Module.RESERVATIONS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT],
    [Module.EXPERIMENTS]: [Permission.VIEW, Permission.CREATE, Permission.EDIT],
    [Module.ATTENDANCE]: [Permission.VIEW],
    [Module.MAINTENANCE]: [Permission.VIEW],
    [Module.PAPERS]: [Permission.VIEW]
  }
}

export function getRolePermissions(role: string): { [key: string]: Permission[] } {
  return ROLE_PERMISSIONS[role] || {}
}

export function hasPermission(role: string, module: Module, permission: Permission): boolean {
  const rolePermissions = getRolePermissions(role)
  const modulePermissions = rolePermissions[module] || []
  return modulePermissions.includes(permission)
}

export function canView(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.VIEW)
}

export function canCreate(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.CREATE)
}

export function canEdit(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.EDIT)
}

export function canDelete(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.DELETE)
}

export function canExport(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.EXPORT)
}

export function canApprove(role: string, module: Module): boolean {
  return hasPermission(role, module, Permission.APPROVE)
}

export function getModulePermissionsForRole(role: string, module: Module): Permission[] {
  const rolePermissions = getRolePermissions(role)
  return rolePermissions[module] || []
}
