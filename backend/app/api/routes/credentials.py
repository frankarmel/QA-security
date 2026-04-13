"""
Routes pour la gestion des credentials chiffrés
"""

from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.db.models import Credential, Project
from app.schemas.credential import (
    CredentialCreate, CredentialResponse, CredentialDetailResponse
)
from app.core.security import CredentialEncryption

router = APIRouter()


@router.get("/{project_id}", response_model=list[CredentialResponse])
async def list_credentials(
    project_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Liste les credentials d'un projet (sans les valeurs !)"""
    result = await db.execute(
        select(Credential).where(Credential.project_id == project_id)
    )
    credentials = result.scalars().all()
    
    return credentials


@router.post("/{project_id}", response_model=CredentialResponse, status_code=status.HTTP_201_CREATED)
async def create_credential(
    project_id: UUID,
    credential_data: CredentialCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crée et chiffre un nouveau credential pour un projet
    La valeur est chiffrée immédiatement et jamais stockée en clair
    """
    # Vérifier que le projet existe
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Vérifier qu'un credential avec ce nom n'existe pas déjà
    result = await db.execute(
        select(Credential).where(
            (Credential.project_id == project_id) &
            (Credential.credential_name == credential_data.credential_name)
        )
    )
    existing = result.scalars().first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Credential '{credential_data.credential_name}' already exists for this project"
        )
    
    # Chiffrer la valeur
    encrypted_value, iv, salt = CredentialEncryption.encrypt(credential_data.value)
    
    # Créer le credential
    credential = Credential(
        project_id=project_id,
        credential_name=credential_data.credential_name,
        credential_type=credential_data.credential_type,
        encrypted_value=encrypted_value,
        iv=iv,
        salt=salt
    )
    
    db.add(credential)
    await db.commit()
    await db.refresh(credential)
    
    return credential


@router.delete("/{project_id}/{credential_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_credential(
    project_id: UUID,
    credential_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Supprime un credential"""
    result = await db.execute(
        select(Credential).where(
            (Credential.id == credential_id) &
            (Credential.project_id == project_id)
        )
    )
    credential = result.scalars().first()
    
    if not credential:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Credential not found"
        )
    
    await db.delete(credential)
    await db.commit()
    
    return None


@router.get("/{project_id}/{credential_id}/decrypt")
async def decrypt_credential(
    project_id: UUID,
    credential_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Déchiffre un credential pour l'utiliser dans un scan
    
    NOTE: À protéger avec une authentification stricte en production
    Seuls les administrateurs et propriétaires du projet peuvent accéder
    """
    result = await db.execute(
        select(Credential).where(
            (Credential.id == credential_id) &
            (Credential.project_id == project_id)
        )
    )
    credential = result.scalars().first()
    
    if not credential:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Credential not found"
        )
    
    try:
        decrypted_value = CredentialEncryption.decrypt(
            credential.encrypted_value,
            credential.salt,
            credential.iv
        )
        
        return {
            "credential_id": credential.id,
            "credential_name": credential.credential_name,
            "credential_type": credential.credential_type,
            "value": decrypted_value
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to decrypt credential: {str(e)}"
        )
