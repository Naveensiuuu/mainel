"""
AgriConnect — Database Configuration
Async SQLAlchemy engine with SQLite (aiosqlite) for local dev.
Switch DATABASE_URL to postgresql+asyncpg://... for production.
"""

import os
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Use SQLite for zero-config local dev; override via env var for production
_BASE_DIR = Path(__file__).resolve().parent.parent.parent  # agriconnect/backend/
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite+aiosqlite:///{_BASE_DIR}/agriconnect.db"
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """FastAPI dependency that yields an async DB session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables."""
    async with engine.begin() as conn:
        from app.models import farm, alert, advisory  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database initialized (SQLite).")
