import pytest
from app.models.admin import Admin
from app.models.admin_role import AdminRole
from app.core.security import get_password_hash


@pytest.mark.asyncio
async def test_super_admin_flag(session):
    role = AdminRole(name="super_admin", is_system=True)
    session.add(role)
    await session.flush()
    admin = Admin(email="sa@test.test", username="sa", hashed_password=get_password_hash("x"),
                  is_superuser=True, role_id=role.id)
    session.add(admin)
    await session.flush()
    assert admin.is_superuser is True
    assert admin.role.name == "super_admin"
