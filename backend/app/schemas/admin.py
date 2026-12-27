from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class AdminBase(BaseModel):
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool = True
    is_superuser: bool = False
    store_id: Optional[uuid.UUID] = None
    role_id: Optional[uuid.UUID] = None


class AdminCreate(AdminBase):
    password: str


class AdminUpdate(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    store_id: Optional[uuid.UUID] = None
    role_id: Optional[uuid.UUID] = None


class AdminOut(AdminBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminRoleBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_system: bool = False


class AdminRoleOut(AdminRoleBase):
    id: uuid.UUID

    class Config:
        from_attributes = True


class PermissionGrant(BaseModel):
    resource: str
    action: str
    scope_store_id: Optional[uuid.UUID] = None
    granted: bool = True
