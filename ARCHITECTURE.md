# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    QA Security Platform                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Frontend Layer (Next.js 16)                                   │
│  ├── Pages: /dashboard, /projects, /scans, /auth              │
│  ├── Components: Cards, Forms, Charts                          │
│  ├── State Management: AuthContext, SWR                        │
│  └── Styling: Tailwind CSS, shadcn/ui                         │
│                       ↓ API Proxy                              │
│  API Layer (/api/proxy)                                        │
│                       ↓ REST                                   │
│  Backend Layer (FastAPI)                                       │
│  ├── Routes: auth, projects, credentials, scans               │
│  ├── Security: JWT, AES-256 encryption, bcrypt                │
│  ├── Services: ZAP, Locust, Reporting                         │
│  └── Database: SQLAlchemy ORM                                 │
│                       ↓                                        │
│  Data Layer (PostgreSQL)                                       │
│  ├── users, projects, credentials, scan_results               │
│  ├── audit_logs, scan_sessions, report_templates              │
│  └── Encrypted storage for sensitive data                     │
│                                                                 │
│  External Services                                             │
│  ├── OWASP ZAP (Port 8080) - Vulnerability scanning           │
│  └── Locust (subprocess) - Load testing                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
qa-security-platform/
├── app/                              # Next.js Frontend
│   ├── api/
│   │   └── proxy/[...path]/route.ts  # API proxy to FastAPI
│   ├── auth/
│   │   ├── login/page.tsx
│   │   └── register/page.tsx
│   ├── dashboard/
│   │   ├── page.tsx                 # Main dashboard
│   │   ├── projects/
│   │   │   ├── create/page.tsx
│   │   │   └── [id]/
│   │   │       ├── page.tsx         # Project details
│   │   │       └── scan/page.tsx
│   │   └── scans/
│   │       ├── new/page.tsx         # Create scan
│   │       ├── [id]/page.tsx        # View results
│   │       └── results/page.tsx
│   ├── layout.tsx
│   ├── page.tsx                     # Home/landing
│   └── globals.css
│
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── auth.py          # User authentication
│   │   │       ├── projects.py      # Project management
│   │   │       ├── credentials.py   # Secure credential handling
│   │   │       └── scans.py         # Scan orchestration
│   │   ├── core/
│   │   │   ├── config.py            # Settings & configuration
│   │   │   └── security.py          # Encryption, hashing, JWT
│   │   ├── db/
│   │   │   ├── database.py          # Connection & session
│   │   │   └── models.py            # SQLAlchemy models
│   │   ├── schemas/                 # Pydantic models
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── credential.py
│   │   │   └── scan.py
│   │   └── services/
│   │       ├── zap_service.py       # OWASP ZAP integration
│   │       └── locust_service.py    # Locust load testing
│   ├── main.py                      # FastAPI app entry
│   ├── pyproject.toml
│   ├── .env.example
│   └── scripts/
│       ├── 01-init-db.sql           # Database schema
│       └── setup-db.py              # DB initialization
│
├── components/
│   └── ui/                          # shadcn/ui components
│       ├── button.tsx
│       ├── card.tsx
│       ├── input.tsx
│       └── ...
│
├── lib/
│   └── auth-context.tsx             # Auth state management
│
├── scripts/                         # Utility scripts
│   ├── 01-init-db.sql
│   └── setup-db.py
│
├── public/                          # Static assets
├── .env.example
├── README.md
├── INSTALLATION.md
├── DEPLOYMENT.md
├── ARCHITECTURE.md (this file)
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.mjs
```

## Data Flow

### User Registration & Login

```
1. User fills registration form
   ↓
2. POST /api/proxy/api/auth/register
   ↓
3. FastAPI validates & hashes password
   ↓
4. Create User in database
   ↓
5. Generate JWT token
   ↓
6. Return token + user info
   ↓
7. Store token in localStorage
   ↓
8. Redirect to /dashboard
```

### Project Creation

```
1. User submits project form
   ↓
2. POST /api/proxy/api/projects
   ↓
3. FastAPI validates data
   ↓
4. Create Project record (owner_id = current user)
   ↓
5. Return project info
   ↓
6. Redirect to project detail page
```

### Security Scan (ZAP)

```
1. User starts ZAP scan from UI
   ↓
2. POST /api/proxy/api/scans/zap/start
   ↓
3. FastAPI creates ScanResult (status: in_progress)
   ↓
4. Background task:
   a. Connect to ZAP daemon
   b. Start scan via ZAP API
   c. Poll for completion (10s intervals)
   d. Parse results
   e. Update database with findings
   f. Set status: completed
   ↓
5. Frontend polls /api/scans/{id}/status
   ↓
6. When complete, fetch full results
   ↓
7. Display vulnerabilities & statistics
```

### Load Test (Locust)

```
1. User starts Locust test
   ↓
2. POST /api/proxy/api/scans/locust/start
   ↓
3. FastAPI creates ScanResult
   ↓
4. Background task:
   a. Generate dynamic Locust file
   b. Execute Locust subprocess
   c. Collect CSV metrics
   d. Parse results
   e. Store in database
   ↓
5. Similar polling as ZAP
```

## Database Schema

### Core Tables

```sql
users
├── id (UUID, PK)
├── email (UNIQUE)
├── password_hash
├── full_name
├── role (analyst, admin, viewer)
└── timestamps

projects
├── id (UUID, PK)
├── name
├── description
├── target_url
├── owner_id (FK → users)
├── status (active, archived)
└── timestamps

credentials
├── id (UUID, PK)
├── project_id (FK → projects)
├── credential_name (UNIQUE per project)
├── encrypted_value (AES-256)
├── iv (initialization vector)
├── salt (PBKDF2 salt)
├── credential_type (basic, bearer, api_key)
└── timestamps

scan_results
├── id (UUID, PK)
├── project_id (FK → projects)
├── scan_type (zap, locust)
├── status (in_progress, completed, failed)
├── vulnerabilities_json (JSONB)
├── metrics_json (JSONB)
├── vulnerability_count (int)
├── critical/high/medium/low counts
├── execution_time_seconds
└── timestamps

audit_logs
├── id (UUID, PK)
├── user_id (FK → users)
├── action
├── resource_type
├── resource_id
├── details (JSONB)
├── ip_address
└── timestamp

scan_sessions
├── id (UUID, PK)
├── scan_result_id (FK → scan_results, UNIQUE)
├── process_id
├── status (running, stopped)
├── progress_percent
└── timestamps
```

## Security Architecture

### Password Security
- Algorithm: bcrypt
- Rounds: 12 (default)
- Never stored in plain text
- Validated against requirements (12+ chars, mixed case, number, special char)

### Credential Encryption
- Algorithm: Fernet (AES-128 authenticated encryption)
- Key derivation: PBKDF2-SHA256 with 480,000 iterations
- Per-credential salt: 16 bytes random
- Stored: encrypted_value + salt (base64 encoded)

### API Authentication
- Method: JWT (JSON Web Tokens)
- Algorithm: HS256 (HMAC with SHA-256)
- Storage: HttpOnly cookies (production)
- Duration: 8 hours
- Validation: Every API request

### Access Control
- Role-based: analyst, admin, viewer
- Ownership: Projects owned by specific user
- Credentials: Only accessible within project scope
- Audit: All actions logged

## API Endpoints

### Authentication
```
POST /api/auth/register     # Create account
POST /api/auth/login        # Get JWT token
GET  /api/auth/me          # Current user info
```

### Projects
```
GET  /api/projects          # List all projects
POST /api/projects          # Create project
GET  /api/projects/{id}     # Get project details
PUT  /api/projects/{id}     # Update project
DEL  /api/projects/{id}     # Delete project
```

### Credentials
```
GET  /api/credentials/{project_id}              # List credentials
POST /api/credentials/{project_id}              # Add credential
DEL  /api/credentials/{project_id}/{cred_id}   # Delete credential
GET  /api/credentials/{project_id}/{cred_id}/decrypt  # Decrypt (admin only)
```

### Scans
```
POST /api/scans/zap/start       # Start ZAP scan
POST /api/scans/locust/start    # Start load test
GET  /api/scans/{id}/status     # Get scan progress
GET  /api/scans/{id}/results    # Get full results
```

### Reports (Future)
```
GET  /api/reports/{scan_id}/html  # Interactive report
GET  /api/reports/{scan_id}/pdf   # PDF export
```

## Service Integration Points

### OWASP ZAP
- Connection: HTTP REST API (localhost:8080 by default)
- Timeout: 300 seconds per request
- Operations: 
  - Start scan: `POST /JSON/ascan/action/scan`
  - Check status: `GET /JSON/ascan/view/status`
  - Get results: `GET /JSON/core/view/alerts`
  - Stop scan: `POST /JSON/ascan/action/stop`

### Locust
- Execution: Subprocess (via Python)
- Locustfile: Dynamically generated per test
- Communication: CSV output files
- Parsing: Custom CSV reader

## Configuration Management

### Environment Variables

**Backend (.env)**
```
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=<32-char key>
ENCRYPTION_KEY=<32-char key>
ZAP_URL=http://localhost:8080
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=False
```

**Frontend (.env.local)**
```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Performance Considerations

### Database
- Indexes on: owner_id, project_id, scan_type, status, scan_date
- JSONB for flexible scan results storage
- Connection pooling (NullPool in dev, pool in production)

### Caching
- No server-side caching in MVP
- Client-side: SWR for API calls
- Future: Redis for session/credential cache

### Async Operations
- Scans run in background tasks
- Non-blocking API responses
- Frontend polls for updates

## Scalability

### Current Limitations (MVP)
- Single scan execution (sequential)
- Credentials in DB (no external vault)
- Locust files generated at runtime
- No horizontal scaling

### Future Improvements
- Parallel scan queuing (Celery)
- External credential vault (HashiCorp Vault)
- Redis caching layer
- Database read replicas
- Kubernetes deployment

## Monitoring & Debugging

### Logging
- Backend: Structured logs to console/file
- Frontend: Browser console
- Database: PostgreSQL logs

### Health Checks
```
GET /                # App root
GET /health         # Health status
GET /docs          # API documentation (Swagger)
GET /redoc         # API documentation (ReDoc)
```

### Debug Mode
- Set `DEBUG=True` in .env
- FastAPI automatic reload on changes
- Detailed error messages
- Console.log in React components

## Testing Strategy

### Unit Tests (TODO)
- Backend: pytest
- Frontend: Jest

### Integration Tests (TODO)
- API endpoint tests
- Database operations

### End-to-End Tests (TODO)
- Playwright / Cypress
- Full user workflows
