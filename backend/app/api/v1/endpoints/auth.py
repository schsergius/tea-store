from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_db_session
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.models.admin import Admin
from app.models.admin_role import AdminRole
from sqlalchemy import select
from app.schemas.admin import AdminOut, AdminLogin
from app.schemas.token import Token

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(data: AdminLogin, session=Depends(get_db_session)):
    result = await session.execute(select(Admin).where(Admin.username == data.username))
    admin = result.scalar_one_or_none()
    if not admin or not verify_password(data.password, admin.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")
    access = create_access_token({"sub": str(admin.id)})
    refresh = create_refresh_token({"sub": str(admin.id)})
    return Token(access_token=access, refresh_token=refresh)


@router.post("/register", response_model=AdminOut)
async def register(data: AdminLogin, session=Depends(get_db_session)):
    result = await session.execute(select(Admin).where(Admin.username == data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Админ уже существует")
    role = await session.execute(select(AdminRole).where(AdminRole.name == "super_admin"))
    role_obj = role.scalar_one_or_none()
    admin = Admin(
        email=data.username + "@example.com",
        username=data.username,
        hashed_password=get_password_hash(data.password),
        is_superuser=True,
        role_id=role_obj.id if role_obj else None,
    )
    session.add(admin)
    await session.flush()
    await session.refresh(admin)
    return admin
