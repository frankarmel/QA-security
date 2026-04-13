# Setup Guide - QA Security Platform

## Prerequisites

Before starting, make sure you have installed:

- **Docker & Docker Compose** - https://docs.docker.com/get-docker/
- **Node.js 18+** - https://nodejs.org/
- **Python 3.10+** - https://www.python.org/downloads/
- **Git** - https://git-scm.com/

Verify installations:
```bash
docker --version          # Should be 24+
docker-compose --version  # Should be 2+
node --version           # Should be 18+
python3 --version        # Should be 3.10+
```

## Quick Start (5 minutes)

### Option 1: Automated Setup (Recommended)

```bash
# Make the startup script executable
chmod +x start.sh

# Run the startup script
./start.sh
```

This will:
1. Start all Docker containers (PostgreSQL, ZAP, Locust)
2. Install backend dependencies
3. Initialize the database with default admin user
4. Install frontend dependencies
5. Start both backend and frontend servers

### Option 2: Manual Setup

#### 1. Start Docker Services

```bash
docker-compose up -d
```

Check services are running:
```bash
docker-compose ps
# Output:
# NAME                    STATUS
# qa_security_db          Up (healthy)
# qa_security_zap         Up (healthy)
# qa_security_locust      Up
```

#### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Initialize database
python3 scripts/setup-db.py

# Start backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be running at: **http://localhost:8000**

#### 3. Setup Frontend (in a new terminal)

```bash
# Install dependencies
npm install  # or: yarn install / pnpm install

# Start development server
npm run dev
```

The frontend will be running at: **http://localhost:3000**

## Accessing the Application

Once everything is running, access:

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://localhost:3000 | Main application UI |
| **Backend API** | http://localhost:8000 | API endpoints |
| **API Docs** | http://localhost:8000/docs | Swagger documentation |
| **ZAP** | http://localhost:8080 | Security scanner |
| **Locust** | http://localhost:8089 | Load testing tool |

## Default Credentials

Use these credentials to login:

- **Email:** admin@qaplatform.local
- **Password:** admin123

⚠️ **IMPORTANT:** Change these credentials immediately in production!

## Environment Configuration

### Backend (.env)

The backend needs a `.env` file in the `backend/` directory:

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` if you need to change:
- Database URL
- API port
- ZAP configuration
- Encryption keys

### Frontend (.env.local)

The frontend needs a `.env.local` file:

```bash
cp .env.example .env.local
```

Configure:
- Backend API URL (should be http://localhost:8000)
- Other frontend settings

## Using Make Commands

Instead of manual commands, use the Makefile:

```bash
make help                # Show all available commands
make install            # Install dependencies
make setup              # Setup database
make start              # Start all services
make docker-up          # Start Docker containers
make docker-logs        # View Docker logs
make clean              # Clean build artifacts
```

## Troubleshooting

### PostgreSQL Connection Failed

```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Port Already in Use

If ports 3000, 8000, 5432, 8080, or 8089 are in use:

```bash
# Find process using port
lsof -i :3000  # Example for port 3000

# Kill the process
kill -9 <PID>

# Or change ports in docker-compose.yml and backend/.env
```

### Database Initialization Failed

```bash
# Reset database
docker exec qa_security_db psql -U postgres -d qa_security_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"

# Reinitialize
cd backend
python3 scripts/setup-db.py
```

### ZAP Not Responding

```bash
# Restart ZAP
docker-compose restart zap

# Check status
curl http://localhost:8080/json/core/action/version
```

### Frontend Not Loading

```bash
# Clear Next.js cache
rm -rf .next

# Reinstall dependencies
rm -rf node_modules
npm install

# Start again
npm run dev
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/my-feature
```

### 2. Make Changes

- Backend: Edit files in `backend/app/`
- Frontend: Edit files in `app/`

### 3. Run Linting & Tests

```bash
make lint
make test
```

### 4. Commit Changes

```bash
git add .
git commit -m "feat: description of changes"
git push origin feature/my-feature
```

### 5. Create Pull Request

Push to GitHub and create a PR for review.

## Database Management

### View Database

```bash
# Connect to PostgreSQL
docker exec -it qa_security_db psql -U postgres -d qa_security_db

# Common commands:
# \dt                 - List tables
# \d users            - Show table structure
# SELECT * FROM users;  - Query data
# \q                  - Quit
```

### Reset Database

```bash
make clean-db  # Keep tables, clear data
make docker-clean  # Remove everything
```

### Backup Database

```bash
docker exec qa_security_db pg_dump -U postgres -d qa_security_db > backup.sql
```

### Restore Database

```bash
docker exec -i qa_security_db psql -U postgres -d qa_security_db < backup.sql
```

## API Testing

### Using Curl

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@qaplatform.local","password":"admin123"}'

# List projects
curl -X GET http://localhost:8000/api/projects \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Using Swagger UI

1. Go to http://localhost:8000/docs
2. Click "Authorize" and enter your JWT token
3. Try out the endpoints directly in the browser

## Stopping Services

```bash
# Stop all services
make stop

# Or manually:
pkill -f "uvicorn main:app"  # Stop backend
pkill -f "next dev"          # Stop frontend
docker-compose down          # Stop Docker containers
```

## Production Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for production setup instructions.

## Getting Help

- Check logs: `docker-compose logs -f`
- API documentation: http://localhost:8000/docs
- Project documentation: See README.md and ARCHITECTURE.md
- Create an issue on GitHub

## Next Steps

1. Login with default credentials
2. Create your first project
3. Add credentials for your test application
4. Run your first security scan (ZAP)
5. Run a load test (Locust)
6. Review the reports

Happy testing! 🚀
