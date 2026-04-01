from pydantic import BaseModel, Field, EmailStr, validator
from typing import ClassVar, List, Optional

class UserSuspendRequest(BaseModel):
    user_id: int
    reason: str

class UserUpdateRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=10, max_length=10)
    password: Optional[str] = None
    role: Optional[List[str]] = None

    allowed_roles: ClassVar[List[str]] = ["admin", "user", "agent", "investor"]

    @validator("phone")
    def phone_must_be_digits(cls, v):
        if v and not v.isdigit():
            raise ValueError("Phone must contain only digits")
        return v

    @validator("role")
    def role_must_be_valid(cls, v):
        if v:
            for r in v:
                if r not in cls.allowed_roles:
                    raise ValueError(f"Role must be one of {cls.allowed_roles}")
        return v

class AssignRoleRequest(BaseModel):
    role: str
    allowed_roles: ClassVar[List[str]] = ["admin", "user", "agent", "investor"]

    @validator("role")
    def role_must_be_valid(cls, v):
        if v not in cls.allowed_roles:
            raise ValueError(f"Role must be one of {cls.allowed_roles}")
        return v
