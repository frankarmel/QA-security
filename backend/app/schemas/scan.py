"""
Schémas Pydantic pour les scans de sécurité
"""

from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from uuid import UUID
from typing import Optional, List, Dict, Any


class ScanResultBase(BaseModel):
    scan_type: str = Field(pattern="^(zap|locust|k6)$")
    scan_name: Optional[str] = None
    target_url: HttpUrl


class ZAPScanCreate(ScanResultBase):
    """Request pour créer un scan ZAP"""
    scan_type: str = "zap"
    credential_id: Optional[UUID] = None  # ID du credential à utiliser


class LocustScanCreate(ScanResultBase):
    """Request pour créer un scan Locust"""
    scan_type: str = "locust"
    load_test_users: int = Field(default=10, ge=1, le=10000)
    load_test_spawn_rate: int = Field(default=1, ge=1, le=1000)
    load_test_duration: int = Field(default=60, ge=10, le=3600)
    login_email: Optional[str] = None
    login_password: Optional[str] = None


class ScanResultResponse(ScanResultBase):
    id: UUID
    project_id: UUID
    status: str
    scan_date: datetime
    created_at: datetime
    completed_at: Optional[datetime] = None
    execution_time_seconds: Optional[int] = None
    
    class Config:
        from_attributes = True


class ZAPResultResponse(ScanResultResponse):
    """Response détaillée pour un scan ZAP"""
    vulnerabilities_json: List[Dict[str, Any]] = []
    vulnerability_count: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    zap_scan_id: Optional[str] = None


class LocustResultResponse(ScanResultResponse):
    """Response détaillée pour un scan Locust"""
    metrics_json: Dict[str, Any] = {}
    load_test_users: Optional[int] = None
    load_test_duration: Optional[int] = None


class ScanStatusResponse(BaseModel):
    """Response pour status d'un scan en cours"""
    scan_id: UUID
    status: str  # in_progress, completed, failed
    progress_percent: int
    execution_time_seconds: Optional[int] = None


class VulnerabilityDetail(BaseModel):
    """Détail d'une vulnérabilité trouvée"""
    id: str
    name: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    description: str
    cwe: Optional[str] = None
    cve: Optional[str] = None
    evidence: Optional[str] = None
    url: Optional[str] = None


class ScanSummary(BaseModel):
    """Résumé d'un scan pour l'affichage dashboard"""
    scan_id: UUID
    scan_type: str
    target_url: str
    status: str
    scan_date: datetime
    execution_time_seconds: Optional[int]
    
    # Counts
    if True:  # Pour ZAP
        vulnerability_count: int = 0
        critical_count: int = 0
        high_count: int = 0
    
    # Pour Locust
    if True:
        load_test_users: Optional[int] = None
        metrics_json: Optional[Dict[str, Any]] = None


class K6ScanCreate(ScanResultBase):
    """Request pour créer un scan K6"""
    scan_type: str = "k6"
    load_test_users: int = Field(default=10, ge=1, le=10000)
    load_test_duration: int = Field(default=60, ge=10, le=3600)
    login_email: Optional[str] = None
    login_password: Optional[str] = None


class K6ResultResponse(ScanResultResponse):
    """Response détaillée pour un scan K6"""
    metrics_json: Dict[str, Any] = {}
    load_test_users: Optional[int] = None
    load_test_duration: Optional[int] = None
