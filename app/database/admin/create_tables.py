# create_tables.py
import asyncio
from app.database.admin.session import engine
from app.models.user import User
from app.database.admin.base import Base

async def init_models():
    async with engine.begin() as conn:
        # This will create all tables defined in Base subclasses
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    asyncio.run(init_models())
    print("Tables created successfully!")
