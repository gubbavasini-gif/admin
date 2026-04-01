from fastapi import Depends, HTTPException, status
from app.core.security import get_current_user
from app.models.user import User

async def admin_required(
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    roles = current_user.role if isinstance(current_user.role, list) else [current_user.role]

    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access only"
        )

    return current_user
