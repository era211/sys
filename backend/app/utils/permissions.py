from enum import Enum
from typing import Dict, List, Set, Optional
from dataclasses import dataclass

class Role(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"

class Module(str, Enum):
    FINANCE = "finance"
    USERS = "users"
    LABORATORIES = "laboratories"
    DEVICES = "devices"
    RESERVATIONS = "reservations"
    EXPERIMENTS = "experiments"
    ATTENDANCE = "attendance"
    MAINTENANCE = "maintenance"
    PAPERS = "papers"
    NOTIFICATIONS = "notifications"

class Permission(str, Enum):
    VIEW = "view"
    CREATE = "create"
    EDIT = "edit"
    DELETE = "delete"
    EXPORT = "export"
    APPROVE = "approve"

@dataclass
class PermissionRule:
    module: Module
    permissions: List[Permission]

ROLE_PERMISSIONS: Dict[Role, Dict[Module, Set[Permission]]] = {
    Role.ADMIN: {
        Module.FINANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT},
        Module.USERS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.LABORATORIES: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.DEVICES: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.RESERVATIONS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.APPROVE},
        Module.EXPERIMENTS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.ATTENDANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT},
        Module.MAINTENANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.PAPERS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.NOTIFICATIONS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
    },
    Role.TEACHER: {
        Module.FINANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE, Permission.EXPORT},
        Module.USERS: {Permission.VIEW, Permission.CREATE, Permission.EDIT},
        Module.LABORATORIES: {Permission.VIEW, Permission.CREATE, Permission.EDIT},
        Module.DEVICES: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.RESERVATIONS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.APPROVE},
        Module.EXPERIMENTS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.ATTENDANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.EXPORT},
        Module.MAINTENANCE: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.PAPERS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
        Module.NOTIFICATIONS: {Permission.VIEW, Permission.CREATE, Permission.EDIT, Permission.DELETE},
    },
    Role.STUDENT: {
        Module.FINANCE: {Permission.VIEW},
        Module.USERS: {Permission.VIEW},
        Module.LABORATORIES: {Permission.VIEW},
        Module.DEVICES: {Permission.VIEW},
        Module.RESERVATIONS: {Permission.VIEW, Permission.CREATE, Permission.EDIT},
        Module.EXPERIMENTS: {Permission.VIEW, Permission.CREATE, Permission.EDIT},
        Module.ATTENDANCE: {Permission.VIEW},
        Module.MAINTENANCE: {Permission.VIEW},
        Module.PAPERS: {Permission.VIEW},
        Module.NOTIFICATIONS: {Permission.VIEW},
    },
}

def get_role_permissions(role: str) -> Dict[Module, Set[Permission]]:
    try:
        role_enum = Role(role)
        return ROLE_PERMISSIONS.get(role_enum, {})
    except ValueError:
        return {}

def has_permission(role: str, module: Module, permission: Permission) -> bool:
    role_permissions = get_role_permissions(role)
    module_permissions = role_permissions.get(module, set())
    return permission in module_permissions

def can_view(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.VIEW)

def can_create(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.CREATE)

def can_edit(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.EDIT)

def can_delete(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.DELETE)

def can_export(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.EXPORT)

def can_approve(role: str, module: Module) -> bool:
    return has_permission(role, module, Permission.APPROVE)

def get_module_permissions_for_role(role: str, module: Module) -> Set[Permission]:
    role_permissions = get_role_permissions(role)
    return role_permissions.get(module, set())

def get_all_roles() -> List[Role]:
    return list(Role)

def get_all_modules() -> List[Module]:
    return list(Module)

def get_all_permissions() -> List[Permission]:
    return list(Permission)
