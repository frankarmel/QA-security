"""
SQLAlchemy models pour la plateforme QA Sécurité
"""

from sqlalchemy import (
    Column, String, Text, Integer, Boolean, DateTime, JSONB, ForeignKey, 
    UniqueConstraint, Index, UUID as SQLUUID, func
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

Base = declarative_base()


class User(Base):
    """Modèle pour les utilisateurs (équipe QA)"""
    __tablename__ = "users"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(String(50), default="analyst", index=True)  # analyst, admin, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")
    
    def __repr__(self):
        return f"<User(email={self.email}, role={self.role})>"


class Project(Base):
    """Modèle pour les projets QA"""
    __tablename__ = "projects"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    target_url = Column(String(2048), nullable=False)
    owner_id = Column(SQLUUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), default="active", index=True)  # active, archived
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="projects")
    credentials = relationship("Credential", back_populates="project", cascade="all, delete-orphan")
    scan_results = relationship("ScanResult", back_populates="project", cascade="all, delete-orphan")
    scan_sessions = relationship("ScanSession", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Project(name={self.name}, target_url={self.target_url})>"


class Credential(Base):
    """Modèle pour les credentials chiffrés"""
    __tablename__ = "credentials"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    project_id = Column(SQLUUID, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    credential_name = Column(String(255), nullable=False)  # admin_login, api_key, etc.
    encrypted_value = Column(Text, nullable=False)  # Valeur chiffrée
    iv = Column(String(255), nullable=False)  # Type de chiffrement
    salt = Column(String(255), nullable=False)  # Salt pour dérivation clé
    credential_type = Column(String(50), default="basic")  # basic, bearer, api_key, oauth2
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Index unique par projet et nom
    __table_args__ = (
        UniqueConstraint('project_id', 'credential_name', name='idx_credentials_unique_name'),
    )
    
    # Relationships
    project = relationship("Project", back_populates="credentials")
    
    def __repr__(self):
        return f"<Credential(name={self.credential_name}, type={self.credential_type})>"


class ScanResult(Base):
    """Modèle pour les résultats des scans"""
    __tablename__ = "scan_results"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    project_id = Column(SQLUUID, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    scan_type = Column(String(50), nullable=False, index=True)  # zap, locust
    scan_name = Column(String(255))
    target_url = Column(String(2048), nullable=False)
    status = Column(String(50), default="in_progress", index=True)  # in_progress, completed, failed, cancelled
    
    # ZAP specific
    zap_scan_id = Column(String(255))
    vulnerabilities_json = Column(JSONB, default=[])
    vulnerability_count = Column(Integer, default=0)
    critical_count = Column(Integer, default=0)
    high_count = Column(Integer, default=0)
    medium_count = Column(Integer, default=0)
    low_count = Column(Integer, default=0)
    
    # Locust specific
    metrics_json = Column(JSONB, default={})
    load_test_users = Column(Integer)
    load_test_duration = Column(Integer)
    
    # General
    raw_report = Column(Text)
    execution_time_seconds = Column(Integer)
    error_message = Column(Text)
    scan_date = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="scan_results")
    scan_session = relationship("ScanSession", back_populates="scan_result", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ScanResult(type={self.scan_type}, status={self.status})>"


class ScanSession(Base):
    """Modèle pour le suivi des sessions de scan en cours"""
    __tablename__ = "scan_sessions"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    scan_result_id = Column(SQLUUID, ForeignKey("scan_results.id", ondelete="CASCADE"), nullable=False, unique=True)
    project_id = Column(SQLUUID, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    process_id = Column(Integer)  # PID du processus
    start_time = Column(DateTime, default=datetime.utcnow)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default="running", index=True)  # running, paused, stopping, stopped
    progress_percent = Column(Integer, default=0)
    
    # Relationships
    scan_result = relationship("ScanResult", back_populates="scan_session")
    project = relationship("Project", back_populates="scan_sessions")
    
    def __repr__(self):
        return f"<ScanSession(status={self.status}, progress={self.progress_percent}%)>"


class AuditLog(Base):
    """Modèle pour l'audit trail"""
    __tablename__ = "audit_logs"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(SQLUUID, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action = Column(String(255), nullable=False, index=True)  # scan_created, credential_added, etc.
    resource_type = Column(String(100))  # project, scan, credential, user
    resource_id = Column(String(255), index=True)
    resource_name = Column(String(255))
    details = Column(JSONB, default={})  # Détails supplémentaires
    ip_address = Column(String(45))  # IPv4 ou IPv6
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(action={self.action}, resource={self.resource_type})>"


class ReportTemplate(Base):
    """Modèle pour les templates de rapport"""
    __tablename__ = "report_templates"
    
    id = Column(SQLUUID, primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    report_type = Column(String(50))  # technical, executive, full
    template_content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ReportTemplate(name={self.name}, type={self.report_type})>"
