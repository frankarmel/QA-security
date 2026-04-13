"""
Gestion des connexions à la base de données PostgreSQL
"""

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.db.models import Base

settings = get_settings()

# Créer le moteur async
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
    pool_pre_ping=True,
    poolclass=NullPool,  # Éviter les problèmes de connexion pooling en dev
)

# Créer une session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    future=True
)


async def get_db() -> AsyncSession:
    """Dependency pour obtenir une session DB dans les routes"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialise les tables de la base de données"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✓ Database tables initialized")


async def close_db():
    """Ferme les connexions à la base de données"""
    await engine.dispose()
    print("✓ Database connections closed")
