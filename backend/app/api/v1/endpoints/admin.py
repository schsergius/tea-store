from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session, get_current_admin
from app.models.admin import Admin
from app.models.admin_role import AdminRole
from app.models.admin_permission import AdminPermission
from app.schemas.admin import AdminOut, AdminCreate, AdminUpdate, AdminRoleOut, PermissionGrant
from app.core.security import get_password_hash
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("/admins", response_model=list[AdminOut])
async def list_admins(session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Admin))
    return result.scalars().all()


@router.post("/admins", response_model=AdminOut)
async def create_admin(data: AdminCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Admin).where(Admin.username == data.username))
    if result.scalar_one_or_none():
        raise HTTPException(400, "Админ уже существует")
    role = await session.execute(select(AdminRole).where(AdminRole.name == "admin"))
    role_obj = role.scalar_one_or_none()
    new_admin = Admin(
        email=data.username + "@example.com",
        username=data.username,
        hashed_password=get_password_hash(data.password),
        is_superuser=False,
        role_id=role_obj.id if role_obj else None,
        store_id=data.store_id,
    )
    session.add(new_admin)
    await session.flush()
    await session.refresh(new_admin)
    return new_admin


@router.get("/roles", response_model=list[AdminRoleOut])
async def list_roles(session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(AdminRole))
    return result.scalars().all()


@router.post("/admins/{admin_id}/permissions")
async def grant_permission(admin_id: UUID, data: PermissionGrant, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    perm = AdminPermission(admin_id=admin_id, resource=data.resource, action=data.action,
                           scope_store_id=data.scope_store_id, granted=data.granted)
    session.add(perm)
    await session.flush()
    return {"ok": True}
