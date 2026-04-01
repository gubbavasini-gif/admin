from fastapi import FastAPI, Depends
from sqlalchemy.future import select

from app.api.routes.v1.admin.admin_routes import router as admin_router
from app.database.admin.session import AsyncSessionLocal
from app.models.user import User
from app.utilis.admin_logger import get_password_hash
from app.core.security import get_current_user

app = FastAPI(
    title="Admin Governance Module",
    version="1.0.0",
    description="Admin approvals, governance, and audit control"
)

# -------------------- ROUTERS --------------------
app.include_router(admin_router, prefix="/api/v1/admin")


# -------------------- ROOT & ADMIN CHECK --------------------
@app.get("/")
async def root():
    return {"message": "Welcome!!! API is running"}

@app.get("/admin")
async def admin_check():
    return {"module": "Admin Governance", "status": "ok"}

# -------------------- PROTECTED TEST --------------------
@app.get("/protected")
async def protected_route(current_user: User = Depends(get_current_user)):
    return {
        "message": "Token is valid",
        "user_email": current_user.email,
        "role": current_user.role
    }

# -------------------- DEV USER (OPTIONAL) --------------------
async def create_test_user():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.email == "test@example.com")
        )
        user = result.scalar_one_or_none()

        if not user:
            test_user = User(
                email="test@example.com",
                phone="1234567890",
                password=get_password_hash("password123"),
                role="admin"
            )
            session.add(test_user)
            await session.commit()
            print(" Test user created")




