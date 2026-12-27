from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db, engine
from app.core.security import decode_token
from app.models.admin import Admin
from app.core.config import settings
from sqlalchemy import select

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_db_session() -> AsyncSession:
    from app.core.database import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        yield session


async def get_current_admin(token: Annotated[str, Depends(oauth2_scheme)], session: AsyncSession = Depends(get_db_session)):
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    admin_id = payload.get("sub")
    result = await session.execute(select(Admin).where(Admin.id == admin_id))
    admin = result.scalar_one_or_none()
    if not admin or not admin.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin not found or inactive")
    return admin


def require_admin():
    return Depends(get_current_admin)
