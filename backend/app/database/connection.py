from pathlib import Path

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from sqlalchemy.orm import DeclarativeBase


BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "atenea.db"

DATABASE_URL = (
    f"sqlite+aiosqlite:///{DATABASE_PATH.as_posix()}"
)


engine = create_async_engine(
    DATABASE_URL,
    echo=False
)


AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def init_db():

    from app.database import models

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():

    async with AsyncSessionLocal() as session:
        yield session