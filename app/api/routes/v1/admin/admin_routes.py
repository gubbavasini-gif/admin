from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.admin.session import get_db
from app.models.user import User
from app.utilis.admin_logger import verify_password, create_access_token
from app.core.permissions import admin_required

# Schemas
from app.schemas.admin.user_schema import (
    UserSuspendRequest,
    UserUpdateRequest,
    AssignRoleRequest
)

# Services
from app.services.admin.user_service import (
    suspend_user,
    get_all_users,
    reactivate_user,
    create_user,
    update_user,
    assign_role,
    revoke_role,
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

# ===================== LOGIN =====================
@router.post("/login")
async def login(email: str, password: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Only admin can login
    roles = user.role if isinstance(user.role, list) else [user.role]
    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can login"
        )

    token = create_access_token({"user_id": user.id, "role": roles})
    return {"access_token": token, "token_type": "bearer"}


# ================= USER MANAGEMENT =================
@router.post("/users")
async def create_user_api(data: UserUpdateRequest, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    return await create_user(admin.id, data, db)

@router.get("/users")
async def get_users_api(admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    users = await get_all_users(admin.id, db)
    return [
        {
            "id": u.id,
            "email": u.email,
            "phone": u.phone,
            "role": u.role if isinstance(u.role, list) else [u.role],
            "is_active": u.is_active,
            "is_suspended": u.is_suspended,
            "created_at": u.created_at,
            "updated_at": u.updated_at,
        }
        for u in users
    ]

@router.get("/users/{id}")
async def get_user_api(id: int, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    user = await db.get(User, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "email": user.email,
        "phone": user.phone,
        "role": user.role if isinstance(user.role, list) else [user.role],
        "is_active": user.is_active,
        "is_suspended": user.is_suspended,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
    }

@router.put("/users/{id}")
async def update_user_api(id: int, data: UserUpdateRequest, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    return await update_user(admin.id, id, data, db)

@router.delete("/users/{id}")
async def deactivate_user_api(id: int, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    await suspend_user(admin.id, UserSuspendRequest(user_id=id, reason="Deactivated"), db)
    return {"message": f"User {id} deactivated successfully"}

@router.put("/users/{id}/reactivate")
async def reactivate_user_api(id: int, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    await reactivate_user(admin.id, id, db)
    return {"message": f"User {id} reactivated successfully"}

@router.put("/users/{id}/suspend")
async def suspend_user_api(id: int, data: UserSuspendRequest, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    await suspend_user(admin.id, data, db)
    return {"message": f"User {id} suspended successfully"}

@router.post("/users/{id}/roles")
async def assign_role_api(id: int, data: AssignRoleRequest, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    return await assign_role(admin.id, id, data, db)

@router.delete("/users/{id}/roles/{role}")
async def revoke_role_api(id: int, role: str, admin=Depends(admin_required), db: AsyncSession = Depends(get_db)):
    return await revoke_role(admin.id, id, role, db)

