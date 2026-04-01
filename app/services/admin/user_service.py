from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.user import User
from app.utilis.admin_logger import get_password_hash
import json

# ---------------- HELPER LOGIC (INLINE USE ONLY) ----------------
def normalize_roles(role):
    if role is None:
        return []
    if isinstance(role, list):
        return role
    if isinstance(role, str):
        # handle JSON string like '["user", "agent"]'
        try:
            parsed = json.loads(role)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
        return [role]
    return []

# ---------------- CREATE USER ----------------
async def create_user(admin_id: int, data, db: AsyncSession):
    roles = data.role
    if roles is None:
        roles = []
    elif isinstance(roles, str):
        roles = [roles]

    user = User(
        email=data.email,
        phone=data.phone,
        password=get_password_hash(data.password),
        role=roles,
        is_active=True,
        is_suspended=False
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return {
        "message": "User created successfully",
        "user_id": user.id,
        "roles": user.role
    }

# ---------------- SUSPEND USER ----------------
async def suspend_user(admin_id: int, data, db: AsyncSession):
    user = await db.get(User, data.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False
    user.is_suspended = True

    # ❗ DO NOT TOUCH roles here
    await db.commit()
    return {"message": f"User {user.email} suspended"}

# ---------------- REACTIVATE USER ----------------
async def reactivate_user(admin_id: int, user_id: int, db: AsyncSession):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = True
    user.is_suspended = False

    # ❗ DO NOT TOUCH roles here
    await db.commit()
    await db.refresh(user)

    return {
        "message": f"User {user.email} reactivated",
        "roles": user.role
    }

# ---------------- GET ALL USERS ----------------
async def get_all_users(admin_id: int, db: AsyncSession):
    result = await db.execute(select(User))
    users = result.scalars().all()

    # normalize roles before returning
    for u in users:
        u.role = normalize_roles(u.role)

    return users

# ---------------- UPDATE USER ----------------
async def update_user(admin_id: int, user_id: int, data, db: AsyncSession):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if data.email is not None:
        user.email = data.email
    if data.phone is not None:
        user.phone = data.phone
    if data.password is not None:
        user.password = get_password_hash(data.password)
    if data.role is not None:
        user.role = normalize_roles(data.role)

    await db.commit()
    await db.refresh(user)

    return {
        "message": "User updated successfully",
        "user_id": user.id,
        "roles": user.role
    }

# ---------------- ASSIGN ROLE ----------------
async def assign_role(admin_id: int, user_id: int, data, db: AsyncSession):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    roles = normalize_roles(user.role)

    if data.role not in roles:
        roles.append(data.role)

    user.role = roles
    await db.commit()
    await db.refresh(user)

    return {
        "message": f"Role '{data.role}' assigned",
        "roles": user.role
    }

# ---------------- REVOKE ROLE ----------------
# ---------------- REVOKE ROLE ----------------
async def revoke_role(admin_id: int, user_id: int, role: str, db: AsyncSession):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    roles = normalize_roles(user.role)

    # 🔧 FIX: remove broken character roles like u,s,e,r
    roles = [r for r in roles if len(r) > 1]

    if role not in roles:
        raise HTTPException(status_code=400, detail="User does not have this role")

    roles.remove(role)
    user.role = roles

    await db.commit()
    await db.refresh(user)

    return {
        "message": f"Role '{role}' revoked",
        "roles": user.role
    }

