#!/usr/bin/env python3
"""
Setup script pour initialiser la base de données PostgreSQL
Crée les tables et insère les données initiales
"""

import asyncio
import os
import sys
from pathlib import Path

# Ajouter le backend au path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from dotenv import load_dotenv
load_dotenv(str(backend_path / ".env"))

from app.db.database import engine
from app.db.models import Base, User
from app.core.security import hash_password


async def init_database():
    """Initialise la base de données"""
    try:
        print("=" * 60)
        print("🔧 Database Initialization Script")
        print("=" * 60)
        
        # Créer toutes les tables
        async with engine.begin() as conn:
            print("\n📦 Creating database tables...")
            await conn.run_sync(Base.metadata.create_all)
            print("✅ Tables created successfully")
        
        # Importer la session pour ajouter des données de test
        from sqlalchemy.ext.asyncio import AsyncSession
        from sqlalchemy.orm import sessionmaker
        from sqlalchemy import select
        
        async_session = sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False
        )
        
        async with async_session() as session:
            # Vérifier s'il y a déjà un utilisateur admin
            result = await session.execute(select(User).filter(User.email == "admin@qaplatform.local"))
            admin_exists = result.scalars().first()
            
            if not admin_exists:
                print("\n👤 Creating default admin user...")
                admin_user = User(
                    email="admin@qaplatform.local",
                    full_name="Admin User",
                    password_hash=hash_password("admin123"),
                    is_active=True,
                    role="admin"
                )
                session.add(admin_user)
                await session.commit()
                print("✅ Admin user created:")
                print("   Email: admin@qaplatform.local")
                print("   Password: admin123")
                print("   ⚠️  Change this password in production!")
            else:
                print("\n⚠️  Admin user already exists, skipping...")
        
        print("\n" + "=" * 60)
        print("✅ Database initialization complete!")
        print("=" * 60)
        print("\n📝 Next steps:")
        print("   1. Start the backend: cd backend && uvicorn main:app --reload")
        print("   2. Start the frontend: pnpm dev")
        print("   3. Go to http://localhost:3000")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during database initialization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_database())
