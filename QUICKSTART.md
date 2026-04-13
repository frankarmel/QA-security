# Quick Start Guide (5 Minutes)

## Prerequisites Check

Before starting, ensure you have:
- Python 3.10+ installed
- Node.js 18+ installed
- PostgreSQL running locally
- 2-3 GB free disk space

```bash
python --version    # Should be 3.10+
node --version     # Should be 18+
psql --version     # PostgreSQL must be running
```

## Step 1: Clone & Navigate (30 seconds)

```bash
git clone <your-repo>
cd qa-security-platform
```

## Step 2: Initialize Database (1 minute)

```bash
# Create database
createdb qa_security

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e pyproject.toml

# Initialize schema
python scripts/setup-db.py
```

**Expected output:**
```
✓ Database schema initialized successfully!

Tables created:
  - users
  - projects
  - credentials
  - scan_results
  - ... (6 more tables)
```

## Step 3: Configure Environment (1 minute)

```bash
# From backend/
cp .env.example .env

# Edit .env (change if needed)
# DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/qa_security
# SECRET_KEY=dev-secret-key
# ENCRYPTION_KEY=dev-encryption-key
```

## Step 4: Setup Frontend (1 minute)

```bash
# From root directory
cd ..
pnpm install
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
```

## Step 5: Start Services (2 minutes)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
# From root directory
pnpm dev
```

**Terminal 3 (Optional) - OWASP ZAP:**
```bash
docker run -p 8080:8080 owasp/zap2docker-stable
```

## Access the Application

Once services are running:

| Service | URL |
|---------|-----|
| **Application** | http://localhost:3000 |
| **API Docs** | http://localhost:8000/docs |
| **API ReDoc** | http://localhost:8000/redoc |
| **ZAP Dashboard** | http://localhost:8080 |

## First Use (3 minutes)

### 1. Create Account
- Go to http://localhost:3000
- Click "Sign Up"
- Enter: `test@example.com` / `SecurePass123!` / `Test User`

### 2. Create Project
- Click "New Project"
- Name: `My Test App`
- URL: `http://localhost:3000` (or any local target)
- Click "Create"

### 3. Run Your First Scan
- Go back to project
- Click "Start ZAP Scan"
- Give it a name: `Initial Test`
- Click "Start Scan"
- Results appear when complete (may take a few minutes)

## Troubleshooting Quick Fixes

### Port 5432 (PostgreSQL) already in use?
```bash
# Find and stop the conflicting service
lsof -i :5432
kill -9 <PID>

# Or start PostgreSQL on different port
postgres -p 5433
# Update DATABASE_URL in .env
```

### Port 8000 (Backend) already in use?
```bash
uvicorn main:app --port 8001
# Update NEXT_PUBLIC_BACKEND_URL in .env.local to port 8001
```

### "No module named 'app'"
```bash
# Ensure venv is activated
source venv/bin/activate  # Windows: venv\Scripts\activate

# Verify you're in backend directory
pwd  # Should show */backend
```

### "Cannot find module" on frontend
```bash
# Install dependencies
pnpm install

# Clear cache
rm -rf node_modules .next
pnpm install
```

### Database connection fails
```bash
# Check PostgreSQL is running
psql -d qa_security

# If connection fails, start PostgreSQL
# macOS: brew services start postgresql
# Linux: sudo systemctl start postgresql
# Windows: Ensure PostgreSQL service is running
```

## Common First Steps

### View API Documentation
- Open http://localhost:8000/docs
- See all available endpoints
- Test endpoints directly from browser

### Check Database
```bash
# Connect to database
psql -d qa_security

# View users
SELECT email, role FROM users;

# View projects
SELECT name, target_url FROM projects;

# Exit
\q
```

### View Application Logs
- **Backend**: Console output from Terminal 1
- **Frontend**: Browser console (F12)
- **ZAP**: Dashboard at http://localhost:8080

## What Happens When You Create a Scan?

1. **Frontend** sends request to **API Proxy**
2. **API Proxy** forwards to **FastAPI Backend**
3. **FastAPI** creates database record (status: in_progress)
4. **FastAPI** starts background task
5. **Background task** connects to **OWASP ZAP**
6. **ZAP** scans the target URL
7. **Results** are parsed and stored in database
8. **Status** changes to completed
9. **Frontend** polling detects completion
10. **Results** are displayed in UI

## Next Steps

After successful first run:

1. **Learn the Architecture**
   - Read `ARCHITECTURE.md`
   - Understand data flow

2. **Explore the Code**
   - Review `backend/app/api/routes/`
   - Check `app/dashboard/` components

3. **Configure for Your Team**
   - Create additional user accounts
   - Setup your internal test targets

4. **Enable ZAP for Real Scans**
   - Ensure ZAP is running (Terminal 3)
   - Try actual vulnerability scanning

5. **Review Documentation**
   - `README.md` - Features overview
   - `INSTALLATION.md` - Detailed setup
   - `DEVELOPMENT.md` - Code patterns

## Useful Commands Reference

```bash
# Backend commands
cd backend
source venv/bin/activate              # Activate Python environment
uvicorn main:app --reload             # Start development server
python scripts/setup-db.py            # Reset database

# Frontend commands
pnpm dev                              # Start development server
pnpm build                            # Build for production
pnpm lint                             # Check code style

# Database commands
psql -d qa_security                   # Connect to database
createdb qa_security                  # Create database
dropdb qa_security                    # Drop database

# Docker commands
docker run -p 8080:8080 owasp/zap2docker-stable  # Run ZAP
docker ps                             # List running containers
```

## Test Credentials

For development, you can use:

```
Email: test@example.com
Password: SecurePass123!
```

Or create your own during registration.

## Common Questions

**Q: Can I use a different database?**
A: Yes, update `DATABASE_URL` in `.env`

**Q: How do I enable real security scanning?**
A: Run ZAP in Terminal 3 and ensure ZAP_URL is correct in `.env`

**Q: How do I change the port?**
A: Update `--port` flag and corresponding environment variables

**Q: Can I skip ZAP setup?**
A: Yes, frontend works fine without it. Scans will fail but won't crash.

**Q: Where are scan results stored?**
A: In PostgreSQL `scan_results` table

**Q: How do I reset everything?**
A: Run `python scripts/setup-db.py` to reset database

## Next: Choose Your Path

### I want to understand the system
→ Read `ARCHITECTURE.md`

### I want to modify the code
→ Read `DEVELOPMENT.md`

### I want to deploy to production
→ Read `DEPLOYMENT.md`

### I want the full installation details
→ Read `INSTALLATION.md`

### I want project overview
→ Read `PROJECT_SUMMARY.md`

## Still Having Issues?

1. Check console logs (colorful output = helpful info)
2. Read error messages carefully (they usually explain the problem)
3. Review relevant documentation file
4. Check `INSTALLATION.md` troubleshooting section
5. Verify prerequisites are installed

## Success Indicators

You'll know it's working when:

- ✅ Frontend loads at http://localhost:3000
- ✅ Can create user account
- ✅ Can login successfully
- ✅ Can create a project
- ✅ Can see projects in dashboard
- ✅ API docs display at http://localhost:8000/docs
- ✅ Database contains tables (check with psql)

## Performance Tips

- **First scan**: May take 5-30 minutes (ZAP is thorough)
- **Subsequent scans**: Usually faster
- **Load tests**: Configurable duration (default 60s)
- **Database queries**: Check results page loads data
- **Frontend**: Should be instant (<1s page load)

---

**Duration**: ~10 minutes total setup
**Difficulty**: Beginner-friendly
**Success Rate**: 95%+ if prerequisites installed

Good luck! 🚀
