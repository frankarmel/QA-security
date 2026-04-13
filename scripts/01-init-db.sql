-- ============================================
-- INIT DATABASE SCHEMA - QA Security Platform
-- ============================================

-- Create UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- TABLE: users
-- Description: Équipe QA - Utilisateurs du système
-- ============================================
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(255),
  role VARCHAR(50) DEFAULT 'analyst',  -- 'analyst', 'admin', 'viewer'
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- ============================================
-- TABLE: projects
-- Description: Projets QA à tester
-- ============================================
CREATE TABLE projects (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  target_url VARCHAR(2048) NOT NULL,
  owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  status VARCHAR(50) DEFAULT 'active',  -- 'active', 'archived'
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_projects_owner ON projects(owner_id);
CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_created ON projects(created_at DESC);

-- ============================================
-- TABLE: credentials
-- Description: Credentials chiffrés AES-256 stockés par projet
-- ============================================
CREATE TABLE credentials (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  credential_name VARCHAR(255) NOT NULL,  -- "admin_login", "api_key", "test_user", etc.
  encrypted_value TEXT NOT NULL,  -- Valeur chiffrée avec Fernet
  iv VARCHAR(255) NOT NULL,  -- Initialization vector (pour ajouter du random)
  salt VARCHAR(255) NOT NULL,  -- Salt pour dérivation PBKDF2
  credential_type VARCHAR(50) DEFAULT 'basic',  -- 'basic', 'bearer', 'api_key', 'oauth2'
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_credentials_project ON credentials(project_id);
CREATE UNIQUE INDEX idx_credentials_unique_name ON credentials(project_id, credential_name);

-- ============================================
-- TABLE: scan_results
-- Description: Résultats des scans ZAP et Locust
-- ============================================
CREATE TABLE scan_results (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  scan_type VARCHAR(50) NOT NULL,  -- 'zap' or 'locust'
  scan_name VARCHAR(255),  -- Nom donné par l'utilisateur
  target_url VARCHAR(2048) NOT NULL,
  status VARCHAR(50) DEFAULT 'in_progress',  -- 'in_progress', 'completed', 'failed', 'cancelled'
  
  -- ZAP spécifique
  zap_scan_id VARCHAR(255),  -- ID du scan côté ZAP
  vulnerabilities_json JSONB DEFAULT '[]',  -- [{id, name, severity, description, cwe, cve, evidence}]
  vulnerability_count INTEGER DEFAULT 0,  -- Cache du nombre total
  critical_count INTEGER DEFAULT 0,
  high_count INTEGER DEFAULT 0,
  medium_count INTEGER DEFAULT 0,
  low_count INTEGER DEFAULT 0,
  
  -- Locust spécifique
  metrics_json JSONB DEFAULT '{}',  -- {rps, response_time, errors, max_response_time, requests_count}
  load_test_users INTEGER,
  load_test_duration INTEGER,  -- en secondes
  
  -- Général
  raw_report TEXT,  -- XML brut de ZAP ou JSON brut de Locust
  execution_time_seconds INTEGER,  -- Temps d'exécution du scan
  error_message TEXT,  -- En cas d'erreur
  scan_date TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_scan_results_project ON scan_results(project_id);
CREATE INDEX idx_scan_results_type ON scan_results(scan_type);
CREATE INDEX idx_scan_results_status ON scan_results(status);
CREATE INDEX idx_scan_results_date ON scan_results(scan_date DESC);

-- ============================================
-- TABLE: audit_logs
-- Description: Traçabilité complète de toutes les actions
-- ============================================
CREATE TABLE audit_logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  action VARCHAR(255) NOT NULL,  -- 'scan_created', 'credential_added', 'report_generated', 'project_deleted', etc.
  resource_type VARCHAR(100),  -- 'project', 'scan', 'credential', 'user'
  resource_id VARCHAR(255),
  resource_name VARCHAR(255),  -- Nom du resource pour faciliter lecture logs
  details JSONB DEFAULT '{}',  -- Détails supplémentaires (ancienne valeur, nouvelle valeur, etc.)
  ip_address VARCHAR(45),  -- IPv4 ou IPv6
  user_agent TEXT,
  timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp DESC);
CREATE INDEX idx_audit_logs_resource ON audit_logs(resource_type, resource_id);

-- ============================================
-- TABLE: scan_sessions
-- Description: Suivi des sessions de scan en cours
-- ============================================
CREATE TABLE scan_sessions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  scan_result_id UUID UNIQUE NOT NULL REFERENCES scan_results(id) ON DELETE CASCADE,
  project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  process_id INTEGER,  -- PID du processus ZAP ou Locust
  start_time TIMESTAMP DEFAULT NOW(),
  last_heartbeat TIMESTAMP DEFAULT NOW(),
  status VARCHAR(50) DEFAULT 'running',  -- 'running', 'paused', 'stopping', 'stopped'
  progress_percent INTEGER DEFAULT 0  -- Pour affichage UI
);

CREATE INDEX idx_scan_sessions_scan ON scan_sessions(scan_result_id);
CREATE INDEX idx_scan_sessions_status ON scan_sessions(status);

-- ============================================
-- TABLE: report_templates
-- Description: Templates pour rapports HTML et PDF
-- ============================================
CREATE TABLE report_templates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name VARCHAR(255) NOT NULL UNIQUE,
  report_type VARCHAR(50),  -- 'technical', 'executive', 'full'
  template_content TEXT,  -- HTML template avec placeholders
  created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- INITIAL DATA
-- ============================================

-- Insérer templates de rapport par défaut
INSERT INTO report_templates (name, report_type, template_content) VALUES
  ('technical_report', 'technical', '<h1>Security Test Report</h1>'),
  ('executive_report', 'executive', '<h1>Executive Summary</h1>'),
  ('full_report', 'full', '<h1>Complete Assessment Report</h1>')
ON CONFLICT (name) DO NOTHING;

-- ============================================
-- PERMISSIONS & SECURITY
-- ============================================
-- (À configurer selon votre setup PostgreSQL)
-- Pour développement local, tout utilisateur peut accéder
-- En production, configurer les rôles PostgreSQL appropriés
