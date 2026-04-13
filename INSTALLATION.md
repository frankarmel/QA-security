# Installation & Setup Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- OWASP ZAP (optional, for actual scanning)

### Step 1: Clone & Setup

```bash
# Create a new directory
mkdir qa-security-platform
cd qa-security-platform

# Install Python backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r pyproject.toml

# Setup environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### Step 2: Initialize Database

```bash
# From backend directory
python scripts/setup-db.py
```

This will:
- Create all database tables
- Initialize default settings
- Print confirmation

### Step 3: Frontend Setup

```bash
# From root directory
pnpm install
cp .env.example .env.local
# Edit .env.local if needed (usually not required for local dev)
```

### Step 4: Start Services

```bash
# Terminal 1: Backend
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2: Frontend  
cd ..
pnpm dev

# Terminal 3 (Optional): OWASP ZAP
docker run -t owasp/zap2docker-stable zap.sh -cmd -port 8080 -host 0.0.0.0
```

### Step 5: Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Detailed Setup

### Database Configuration

PostgreSQL must be installed and running:

```bash
# Create database
createdb qa_security

# Or with password (if needed)
createdb -U postgres -h localhost qa_security
```

Update `.env`:
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/qa_security
```

### Backend Configuration

```bash
cd backend

# Python version check (should be 3.10+)
python --version

# Create virtual environment
python -m venv venv

# Activate venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -e pyproject.toml

# Create .env
cp .env.example .env

# Edit critical values
nano .env
```

Key environment variables:
- `SECRET_KEY`: JWT signing key (generate: `openssl rand -hex 32`)
- `ENCRYPTION_KEY`: Credential encryption key (generate: `openssl rand -hex 32`)
- `DATABASE_URL`: PostgreSQL connection string
- `ZAP_URL`: OWASP ZAP daemon URL (default: http://localhost:8080)

### Frontend Configuration

```bash
# From root directory
pnpm install

# Create .env.local
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
```

## Running the Application

### Development Mode

```bash
# Terminal 1: Backend (from backend/)
uvicorn main:app --reload

# Terminal 2: Frontend (from root/)
pnpm dev

# Terminal 3: ZAP (optional, from anywhere)
docker run -t owasp/zap2docker-stable zap.sh -cmd -port 8080 -host 0.0.0.0
```

### Production Mode

See `DEPLOYMENT.md` for Docker and production setup.

## Test the Application

### 1. Create User Account

Navigate to http://localhost:3000/auth/register

Requirements:
- Email: Any valid email
- Password: Min 12 chars, uppercase, lowercase, number, special char
- Full Name: Your name

### 2. Create Project

After login, click "New Project":
- Name: My Test App
- Target URL: http://localhost:3000 (or any local app)
- Description: Optional

### 3. Start a Scan

From project page, click "Start ZAP Scan":
- Scan Name: Test Scan
- Target URL: Same as project or different

Note: Will fail if ZAP is not running

### 4. View Results

Scan will run in background. Results appear when complete.

## Troubleshooting

### Backend won't start

```
Error: can't connect to database
→ Check PostgreSQL is running
→ Verify DATABASE_URL in .env
→ Run: psql -U postgres -h localhost -d qa_security

Error: ModuleNotFoundError
→ Activate venv: source venv/bin/activate
→ Reinstall: pip install -e pyproject.toml

Error: Port 8000 already in use
→ Use different port: uvicorn main:app --port 8001
```

### Frontend won't start

```
Error: Cannot find module
→ Run: pnpm install
→ Clear cache: rm -rf node_modules .next && pnpm install

Error: Connection refused (backend)
→ Check NEXT_PUBLIC_BACKEND_URL in .env.local
→ Verify backend is running on port 8000
```

### Database issues

```
Error: createdb: command not found
→ PostgreSQL not in PATH
→ Use: /usr/bin/createdb on Mac/Linux
→ Use SQL GUI like pgAdmin instead

Error: relation "users" already exists
→ Database already initialized
→ OR run: python scripts/setup-db.py again
```

### ZAP Integration

```
Error: Failed to connect to ZAP
→ Install ZAP: https://www.zaproxy.org/
→ Or use Docker: docker run -p 8080:8080 owasp/zap2docker-stable
→ Check: curl http://localhost:8080/

Error: CORS issues with ZAP
→ ZAP default runs on 8080
→ FastAPI should proxy correctly (check logs)
```

## Accessing the Database

### Using psql

```bash
psql -U postgres -d qa_security
\dt                    # List all tables
SELECT * FROM users;   # View users
\q                     # Exit
```

### Using Python

```python
import asyncio
from app.db.database import AsyncSessionLocal
from app.db.models import User

async def check_db():
    async with AsyncSessionLocal() as session:
        result = await session.execute("SELECT * FROM users")
        print(result.fetchall())

asyncio.run(check_db())
```

### Using pgAdmin (GUI)

```bash
docker run -p 5050:80 dpage/pgadmin4
# Go to http://localhost:5050
# Login: admin@admin.com / admin
```

## Security Notes

1. **Change default keys in production**
   - Generate new SECRET_KEY and ENCRYPTION_KEY
   - Store in environment, not in .env file

2. **Database passwords**
   - Use strong PostgreSQL passwords
   - Don't commit .env to git

3. **API keys**
   - If using ZAP with API key, generate and store securely
   - Keep JWT tokens secure

4. **HTTPS**
   - Use HTTPS in production
   - Configure CORS properly

## Next Steps

1. Review `README.md` for architecture overview
2. Check `backend/app/api/routes/` for API endpoints
3. Explore `app/dashboard/` for frontend structure
4. Read `DEPLOYMENT.md` for production setup
5. Configure your team's access

## Support

- Check logs: `tail -f backend.log`
- API docs: http://localhost:8000/docs
- Database schema: `scripts/01-init-db.sql`
- Frontend components: `components/ui/`

## Cleanup

To reset the database:

```bash
# Drop and recreate
dropdb qa_security
createdb qa_security
python scripts/setup-db.py
```

To clear all caches:

```bash
# Backend
rm -rf __pycache__ .pytest_cache

# Frontend
rm -rf node_modules .next
pnpm install
```
