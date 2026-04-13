"""
Configuration FastAPI pour la plateforme QA Sécurité
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL", 
        "postgresql+asyncpg://user:password@localhost/qa_security"
    )
    
    # JWT & Security
    secret_key: str = os.getenv(
        "SECRET_KEY",
        "dev-secret-key-change-in-production"
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480  # 8 heures
    
    # Encryption for credentials
    encryption_key: str = os.getenv(
        "ENCRYPTION_KEY",
        "dev-encryption-key-change-in-production"
    )
    
    # ZAP Configuration
    zap_url: str = os.getenv("ZAP_URL", "http://localhost:8080")
    zap_api_key: str = os.getenv("ZAP_API_KEY", "")  # Si ZAP nécessite une clé
    
    # Locust Configuration
    locust_timeout_seconds: int = 3600  # 1 heure max par défaut
    
    # Server
    host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    port: int = int(os.getenv("SERVER_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # CORS
    cors_origins: list[str] = [
        "http://localhost:3000",  # Next.js dev
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    # Application
    app_name: str = "QA Security Platform"
    app_version: str = "0.1.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
