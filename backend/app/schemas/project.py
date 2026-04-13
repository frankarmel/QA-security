"""
Schémas Pydantic pour les projets QA
"""

from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from uuid import UUID
from typing import Optional


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    target_url: HttpUrl


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_url: Optional[HttpUrl] = None
    status: Optional[str] = Field(default=None, pattern="^(active|archived)$")


class ProjectResponse(ProjectBase):
    id: UUID
    owner_id: UUID
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectDetailResponse(ProjectResponse):
    """Response avec détails supplémentaires"""
    credentials_count: Optional[int] = 0
    last_scan_date: Optional[datetime] = None
    vulnerabilities_summary: Optional[dict] = None
