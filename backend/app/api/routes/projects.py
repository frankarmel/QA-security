"""
Routes pour la gestion des projets QA
"""

from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.db.database import get_db
from app.db.models import Project, User
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse
)

router = APIRouter()


async def get_current_user(db: AsyncSession = Depends(get_db)) -> User:
    """Dépendance pour récupérer l'utilisateur courant"""
    result = await db.execute(select(User).limit(1))
    return result.scalars().first()


@router.get("/", response_model=list[ProjectResponse])
async def list_projects(db: AsyncSession = Depends(get_db)):
    """Liste les projets de l'utilisateur courant"""
    result = await db.execute(select(Project))
    projects = result.scalars().all()
    return projects


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crée un nouveau projet"""
    project = Project(
        name=project_data.name,
        description=project_data.description,
        target_url=str(project_data.target_url),
        owner_id=current_user.id
    )
    
    db.add(project)
    await db.commit()
    await db.refresh(project)
    
    return project


from sqlalchemy.orm import selectinload

@router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Récupère les détails d'un projet"""
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.credentials))
        .where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    credentials_count = len(project.credentials) if project.credentials else 0
    
    return ProjectDetailResponse(
        **{c.key: getattr(project, c.key) for c in project.__table__.columns},
        credentials_count=credentials_count
    )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Met à jour un projet"""
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Mettre à jour les champs fournis
    if project_data.name is not None:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    if project_data.target_url is not None:
        project.target_url = str(project_data.target_url)
    if project_data.status is not None:
        project.status = project_data.status
    
    await db.commit()
    await db.refresh(project)
    
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Supprime un projet"""
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalars().first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    await db.delete(project)
    await db.commit()
    
    return None


@router.get("/{project_id}/scans")
async def get_project_scans(
    project_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Liste les scans d'un projet"""
    from app.db.models import ScanResult
    result = await db.execute(
        select(ScanResult)
        .where(ScanResult.project_id == project_id)
        .order_by(ScanResult.created_at.desc())
    )
    scans = result.scalars().all()
    return [
        {
            "id": str(s.id),
            "scan_type": s.scan_type,
            "scan_name": s.scan_name,
            "status": s.status,
            "scan_date": s.scan_date.isoformat() if s.scan_date else None,
            "vulnerability_count": s.vulnerability_count,
            "critical_count": s.critical_count,
            "high_count": s.high_count,
        }
        for s in scans
    ]
