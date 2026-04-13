"""
Schémas Pydantic pour les credentials chiffrés
"""

from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional


class CredentialBase(BaseModel):
    credential_name: str = Field(min_length=1, max_length=255)
    credential_type: str = Field(
        default="basic",
        pattern="^(basic|bearer|api_key|oauth2)$"
    )


class CredentialCreate(CredentialBase):
    """Pour créer un credential avec la valeur en clair"""
    value: str = Field(min_length=1)


class CredentialResponse(CredentialBase):
    """Response sans exposer la valeur chiffrée"""
    id: UUID
    project_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CredentialDetailResponse(CredentialResponse):
    """Response avec infos supplémentaires"""
    value_preview: Optional[str] = None  # Les 4 premiers caractères seulement
