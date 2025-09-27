from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Crear motor asíncrono
engine = create_async_engine(
    settings.database_url,
    echo=True,
)

# Crear sessionmaker para AsyncSession
AsyncSessionLocal = sessionmaker( # type: ignore[arg-type]

    engine,  # 👈 aquí pasamos el AsyncEngine directamente # type: ignore[arg-type]

    expire_on_commit=False,
    class_=AsyncSession,
)

# Dependencia para FastAPI
from collections.abc import AsyncGenerator

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session: # type: ignore[arg-type]

        yield session