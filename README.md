# QA Security Platform

Plateforme de test QA sécurité pour applications bancaires. Combines OWASP ZAP scanning and Locust load testing.

## Architecture

- **Backend**: FastAPI (Python) + PostgreSQL
- **Frontend**: Next.js 16 (TypeScript/React)
- **Security Scanners**: OWASP ZAP + Locust
- **Deployment**: Docker + Local Network

## Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Docker (optional)
- OWASP ZAP installed locally or via Docker

## Installation

### 1. Database Setup

```bash
# Create PostgreSQL database
createdb qa_security

# Export database URL
export DATABASE_URL="postgresql://user:password@localhost:5432/qa_security"
```

### 2. Backend Setup

```bash
cd backend

# Install dependencies using uv
uv pip install -r pyproject.toml

# Initialize database
python scripts/setup-db.py

# Create .env file
cp .env.example .env
# Edit .env with your configuration
```

### 3. Frontend Setup

```bash
# Install dependencies
pnpm install

# Create .env.local
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
```

## Running the Application

### Start Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### Start Frontend

```bash
pnpm dev
```

### Start OWASP ZAP (separate terminal)

```bash
# Docker
docker run -t owasp/zap2docker-stable zap.sh -cmd \
  -port 8080 \
  -host 0.0.0.0

# Or native installation
zaproxy
```

## API Documentation

Once backend is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Default Users

For development, you can create users via:
- POST /api/auth/register
- POST /api/auth/login

## Project Structure

```
.
├── app/                      # Next.js frontend
│   ├── api/                  # API proxy routes
│   ├── auth/                 # Authentication pages
│   ├── dashboard/            # Dashboard pages
│   └── page.tsx              # Home page
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── api/routes/       # API endpoints
│   │   ├── core/             # Configuration & security
│   │   ├── db/               # Database models
│   │   ├── schemas/          # Pydantic schemas
│   │   └── services/         # Business logic (ZAP, Locust)
│   ├── scripts/              # Database setup
│   └── main.py               # FastAPI app
├── scripts/                  # Utility scripts
└── README.md
```

## Features Implemented

### Phase 1: Infrastructure ✓
- PostgreSQL schema with all tables
- SQLAlchemy models
- Database initialization script

### Phase 2: Backend ✓
- FastAPI application setup
- Authentication (register, login, JWT)
- Project management (CRUD)
- Credential management (AES-256 encryption)
- ZAP service integration
- Locust service integration

### Phase 3: Frontend (In Progress)
- Home page
- Login/Register pages
- Dashboard
- (To implement: Projects list, Scan creation, Results viewer)

### Phase 4: Reports (TODO)
- HTML interactive reports
- PDF export

### Phase 5: Security (TODO)
- Complete audit logging
- Rate limiting
- Input validation

## Security Notes

1. **Credential Encryption**: All credentials are encrypted using Fernet (AES-256) with PBKDF2 key derivation
2. **Password Hashing**: User passwords are hashed with bcrypt
3. **JWT Authentication**: Token-based authentication for API
4. **Network**: Designed for local network only (no external VPN needed)

## Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost/qa_security
SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key
ZAP_URL=http://localhost:8080
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=False
```

### Frontend (.env.local)
```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Development Tips

1. **Enable Debug Mode**: Set `DEBUG=True` in backend .env for detailed error messages
2. **Database Migrations**: Use `setup-db.py` to reset database
3. **ZAP Health Check**: POST to `/health` to verify ZAP connectivity
4. **Locust Files**: Dynamically generated at runtime in `/tmp/locust_*`

## Known Limitations

- V1 MVP: ZAP + Locust only (Nuclei in V2)
- Load testing requires Locust installed: `pip install locust`
- Single-threaded scan execution (parallel scans in V2)

## Deployment

See `docker-compose.yml` for production deployment with containers.

## Support

For issues or questions, check the documentation or create an issue in the repository.

## License

Confidential - Banking Security Platform
