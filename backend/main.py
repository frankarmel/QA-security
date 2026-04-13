"""
FastAPI Application - QA Security Platform
Main entry point pour le backend
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.db.database import init_db, close_db, engine
from app.db.models import Base

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events pour FastAPI"""
    # Startup
    print(f"Starting {settings.app_name} v{settings.app_version}...")
    print(f"Database: {settings.database_url}")
    print(f"Debug: {settings.debug}")
    
    # Créer les tables si elles n'existent pas
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    # Shutdown
    print("Shutting down application...")
    await close_db()


# Créer l'app FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Plateforme de test QA sécurité pour applications bancaires",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# Routes de base
# ============================================

@app.get("/")
async def root():
    """Route de santé / root"""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health():
    """Route de health check"""
    return {
        "status": "healthy",
        "database": "connected"
    }


# ============================================
# Error Handlers
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Gestion globale des erreurs"""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else None
        }
    )


# ============================================
# Routes
# ============================================

from app.api.routes import auth, projects, credentials, scans

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(credentials.router, prefix="/api/credentials", tags=["credentials"])
app.include_router(scans.router, prefix="/api/scans", tags=["scans"])
# app.include_router(reports.router, prefix="/api/reports", tags=["reports"])  # À implémenter


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
