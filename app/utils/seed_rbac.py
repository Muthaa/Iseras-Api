from sqlalchemy.orm import Session
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
import uuid

def seed_rbac(db: Session):
    def get_or_create_role(name: str) -> Role:
        role = db.query(Role).filter_by(name=name).first()
        if not role:
            role = Role(id=str(uuid.uuid4()), name=name)
            db.add(role)
            db.commit()
            db.refresh(role)
        return role

    def get_or_create_permission(name: str) -> Permission:
        perm = db.query(Permission).filter_by(name=name).first()
        if not perm:
            perm = Permission(id=str(uuid.uuid4()), name=name)
            db.add(perm)
            db.commit()
            db.refresh(perm)
        return perm

    def assign_permission(role: Role, permission: Permission):
        exists = db.query(RolePermission).filter_by(role_id=role.id, permission_id=permission.id).first()
        if not exists:
            rp = RolePermission(role_id=role.id, permission_id=permission.id)
            db.add(rp)
            db.commit()

    # Define roles and their permissions
    role_map = {
        "admin": ["manage_users", "view_insights", "edit_content"],
        "user": ["view_content", "create_journal"],
        "moderator": ["view_users", "edit_content"]
    }

    for role_name, perms in role_map.items():
        role = get_or_create_role(role_name)
        for perm in perms:
            p = get_or_create_permission(perm)
            assign_permission(role, p)

    print("RBAC seed complete.")
