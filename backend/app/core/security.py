"""
Module de sécurité pour chiffrage AES-256 des credentials
et gestion d'authentification JWT
"""

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
import base64

from app.core.config import get_settings

settings = get_settings()

# Contexte password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ============================================
# PASSWORD HASHING (Authentification utilisateurs)
# ============================================

def hash_password(password: str) -> str:
    """Hash un password avec bcrypt"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie si un password match le hash"""
    return pwd_context.verify(plain_password, hashed_password)


# ============================================
# JWT TOKEN MANAGEMENT
# ============================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Crée un JWT token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.secret_key, 
        algorithm=settings.algorithm
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Décode un JWT token"""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload
    except JWTError:
        return None


# ============================================
# CREDENTIAL ENCRYPTION (AES-256 avec Fernet)
# ============================================

def _derive_key_from_secret(salt: bytes) -> bytes:
    """Dérive une clé de chiffrement à partir de la clé secrète"""
    # Utiliser PBKDF2 pour dériver une clé stable
    derived = hashlib.pbkdf2_hmac(
        'sha256',
        settings.encryption_key.encode(),
        salt,
        iterations=480000,  # NIST recommendation
        dklen=32  # 32 bytes = 256 bits
    )
    return base64.urlsafe_b64encode(derived)


class CredentialEncryption:
    """Classe pour chiffrer/déchiffrer les credentials"""
    
    @staticmethod
    def encrypt(plain_value: str) -> tuple[str, str, str]:
        """
        Chiffre une valeur credential
        
        Returns:
            (encrypted_value, iv, salt)
        """
        # Générer salt et IV aléatoires
        salt = secrets.token_bytes(16)
        
        # Dériver la clé
        key = _derive_key_from_secret(salt)
        cipher = Fernet(key)
        
        # Chiffrer la valeur
        encrypted = cipher.encrypt(plain_value.encode())
        
        # Retourner en format string base64
        return (
            encrypted.decode(),
            "fernet",  # IV est implicite dans Fernet
            base64.b64encode(salt).decode()
        )
    
    @staticmethod
    def decrypt(encrypted_value: str, salt: str, iv: str = "fernet") -> str:
        """
        Déchiffre une valeur credential
        
        Args:
            encrypted_value: Valeur chiffrée
            salt: Salt utilisé (base64 encoded)
            iv: Type de chiffrement (fernet par défaut)
        """
        try:
            # Décoder le salt
            salt_bytes = base64.b64decode(salt.encode())
            
            # Dériver la clé
            key = _derive_key_from_secret(salt_bytes)
            cipher = Fernet(key)
            
            # Déchiffrer
            decrypted = cipher.decrypt(encrypted_value.encode())
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Failed to decrypt credential: {str(e)}")


# ============================================
# VALIDATION UTILITIES
# ============================================

def is_strong_password(password: str) -> tuple[bool, str]:
    """
    Valide si un password est suffisamment fort
    
    Requirements:
    - Au moins 12 caractères
    - Au moins une majuscule
    - Au moins une minuscule
    - Au moins un chiffre
    - Au moins un caractère spécial
    """
    if len(password) < 12:
        return False, "Password must be at least 12 characters long"
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not any(c in special_chars for c in password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"
