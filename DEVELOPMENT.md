# Development Guide

## Getting Started as a Developer

### Initial Setup (One Time)

```bash
# Clone repository
git clone <repo>
cd qa-security-platform

# Install dependencies
pnpm install
cd backend && pip install -e pyproject.toml && cd ..

# Setup environment files
cp .env.example .env
cp backend/.env.example backend/.env
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
```

### Daily Workflow

```bash
# Terminal 1: Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn main:app --reload

# Terminal 2: Frontend
pnpm dev

# Terminal 3 (optional): ZAP for testing
docker run -p 8080:8080 owasp/zap2docker-stable
```

## Code Structure Decisions

### Frontend (Next.js)

**Why Next.js 16?**
- React 19 support
- Built-in API routes (proxy)
- Server Components for better performance
- File-based routing
- Built-in Tailwind support

**Component Organization**
- `app/` - Page components (one per route)
- `components/ui/` - Reusable UI components
- `lib/` - Utilities and contexts
- `public/` - Static assets

**State Management**
- `useAuth()` - Authentication context
- `SWR` - Data fetching & caching
- Local `useState` - Component state

### Backend (FastAPI)

**Why FastAPI?**
- Fast performance
- Automatic API documentation
- Strong typing with Pydantic
- Native async/await support
- Easy ZAP/Locust integration

**Code Organization**
```
app/
├── api/routes/          # Endpoint definitions
├── core/                # Config & security
├── db/                  # ORM & models
├── schemas/             # Request/response models
└── services/            # Business logic
```

**Request Flow**
```
Route Handler
  → Pydantic validation
  → Service logic
  → Database operations
  → Response
```

## Common Development Tasks

### Adding a New API Endpoint

1. **Create schema** (`app/schemas/new_feature.py`)
```python
from pydantic import BaseModel

class NewFeatureRequest(BaseModel):
    name: str
    value: int
```

2. **Create route** (`app/api/routes/new_feature.py`)
```python
from fastapi import APIRouter

router = APIRouter()

@router.post("/feature", response_model=dict)
async def create_feature(data: NewFeatureRequest, db = Depends(get_db)):
    # Handle request
    return {"success": True}
```

3. **Register route** in `main.py`
```python
from app.api.routes import new_feature
app.include_router(new_feature.router, prefix="/api/feature")
```

### Adding a Frontend Page

1. **Create page component**
```typescript
// app/new-page/page.tsx
'use client';

export default function NewPage() {
  return <div>Content</div>;
}
```

2. **Use existing patterns**
- Import `useAuth()` for protected pages
- Use `Card`, `Button`, `Input` from shadcn/ui
- Style with Tailwind classes

### Encrypting Sensitive Data

```python
from app.core.security import CredentialEncryption

# Encrypt
encrypted_value, iv, salt = CredentialEncryption.encrypt("secret")

# Decrypt
value = CredentialEncryption.decrypt(encrypted_value, salt, iv)
```

### Adding Database Migration

1. **Update schema** in `scripts/01-init-db.sql`
2. **Create new migration** script if needed
3. **Run setup**
```bash
python scripts/setup-db.py
```

## Testing Locally

### Test User Flow

1. **Register**
   - Visit http://localhost:3000/auth/register
   - Email: test@example.com
   - Password: SecurePass123!

2. **Create Project**
   - Enter project name and target URL
   - Try: http://localhost:3000 or http://192.168.1.x:port

3. **Start Scan** (requires ZAP)
   - Click "Start ZAP Scan"
   - Monitor on http://localhost:8080

### Test API Directly

```bash
# Test registration
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "full_name": "Test User"
  }'

# Test login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'

# View API docs
open http://localhost:8000/docs
```

## Debugging Tips

### Backend Debugging

```python
# Add debug prints
console.log("[v0] Variable value:", variable)

# Use pdb
import pdb; pdb.set_trace()

# Check database directly
psql -d qa_security
SELECT * FROM users;
```

### Frontend Debugging

```javascript
// Browser console
console.log("[v0] State:", state);

// React DevTools
// Install: https://react-devtools-tutorial.vercel.app/

// Network tab
F12 → Network → See API calls
```

### Database Debugging

```bash
# Connect
psql -d qa_security

# Useful commands
\dt                          # List tables
\d table_name               # Describe table
SELECT * FROM users;        # Query data
SELECT * FROM audit_logs ORDER BY timestamp DESC; # Recent activity
```

## Code Style

### Backend (Python)

```python
# Use type hints
def process_data(input: str) -> dict:
    pass

# Use meaningful names
user_credentials = fetch_user_creds()

# Comment complex logic
# AES-256 encryption with PBKDF2 key derivation
encrypted = cipher.encrypt(data)
```

### Frontend (TypeScript)

```typescript
// Use interfaces for types
interface User {
  id: string;
  email: string;
}

// Use descriptive component names
function ProjectCard({ project }: { project: Project }) {
  return <card>{project.name}</card>;
}

// Use constants for magic strings
const API_URL = '/api/proxy/api';
```

## Performance Optimization

### Frontend
- Use SWR for caching
- Lazy load components with `dynamic()`
- Optimize images with Next.js Image
- Use `memo()` for expensive components

### Backend
- Add database indexes
- Use connection pooling
- Cache frequently accessed data
- Use async for I/O operations

### Database
- View slow queries: `SELECT * FROM pg_stat_statements`
- Add indexes: `CREATE INDEX idx_name ON table(column)`
- Analyze plans: `EXPLAIN ANALYZE SELECT ...`

## Version Control

### Branch naming
```
feature/add-user-settings
bugfix/fix-login-issue
refactor/improve-database-queries
```

### Commit messages
```
feat: Add user project filtering
fix: Correct credential encryption bug
refactor: Simplify auth flow
docs: Update API documentation
```

### Before pushing
```bash
# Run linting (if configured)
pnpm lint

# Check types
pnpm type-check

# Test locally
```

## Documentation

### Code Comments
```python
# Good: Explains WHY, not WHAT
# We use PBKDF2 because it's resistant to GPU attacks
encrypted = hash_password(password)

# Bad: Restates the code
# Hash the password
hashed = hash_password(password)
```

### Documentation updates
- Update README.md if adding features
- Update ARCHITECTURE.md for structural changes
- Add inline comments for complex algorithms

## Useful Commands

### Database
```bash
# Reset database
dropdb qa_security
createdb qa_security
python scripts/setup-db.py

# Backup
pg_dump qa_security > backup.sql

# Restore
psql qa_security < backup.sql
```

### Python
```bash
# Activate venv
source backend/venv/bin/activate

# Update dependencies
pip install --upgrade -e pyproject.toml

# Run script
python scripts/setup-db.py
```

### Node/Frontend
```bash
# Install deps
pnpm install

# Run dev server
pnpm dev

# Build for production
pnpm build

# Start production build
pnpm start

# Linting (if configured)
pnpm lint
```

### Docker
```bash
# Build image
docker build -t qa-platform .

# Run container
docker run -p 8000:8000 qa-platform

# View logs
docker logs -f container_name
```

## Common Issues & Solutions

### "Port already in use"
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>

# Or use different port
uvicorn main:app --port 8001
```

### "Module not found"
```bash
# Activate venv
source venv/bin/activate

# Reinstall dependencies
pip install -e pyproject.toml
```

### "CORS error"
- Check `NEXT_PUBLIC_BACKEND_URL` in .env.local
- Ensure backend is running
- Check backend CORS settings in main.py

### "Database connection failed"
```bash
# Check PostgreSQL is running
psql -U postgres

# Check credentials in .env
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost/qa_security
```

### Frontend not updating
```bash
# Clear Next.js cache
rm -rf .next

# Restart dev server
pnpm dev
```

## Contributing Guidelines

1. **Fork the repository**
2. **Create feature branch** (`git checkout -b feature/my-feature`)
3. **Make changes** with descriptive commits
4. **Test locally** (run dev servers, manual testing)
5. **Push branch** and create pull request
6. **Code review** - address feedback
7. **Merge** when approved

## Resources

- **API Docs**: http://localhost:8000/docs
- **Next.js Docs**: https://nextjs.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Tailwind CSS**: https://tailwindcss.com
- **Pydantic**: https://docs.pydantic.dev
- **SQLAlchemy**: https://docs.sqlalchemy.org
