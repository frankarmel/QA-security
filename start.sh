#!/bin/bash

# QA Security Platform - Startup Script
# This script sets up and starts the entire application stack

set -e

echo "================================"
echo "QA Security Platform - Startup"
echo "================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Check requirements
echo "Checking requirements..."

# Check Docker
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi
print_status "Docker found"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed"
    exit 1
fi
print_status "Docker Compose found"

# Check Node.js
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed"
    exit 1
fi
print_status "Node.js found ($(node --version))"

# Check Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi
print_status "Python 3 found ($(python3 --version))"

echo ""
echo "Starting services..."
echo ""

# Start Docker containers
print_info "Starting Docker containers (PostgreSQL, ZAP, Locust)..."
docker-compose up -d

# Wait for PostgreSQL to be ready
print_info "Waiting for PostgreSQL to be ready..."
sleep 5
for i in {1..30}; do
    if docker exec qa_security_db pg_isready -U postgres &> /dev/null; then
        print_status "PostgreSQL is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "PostgreSQL failed to start"
        exit 1
    fi
    sleep 1
done

# Initialize backend
print_info "Setting up backend..."
cd backend

# Create Python virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install dependencies
print_info "Installing Python dependencies..."
pip install -e . > /dev/null 2>&1

# Initialize database
print_info "Initializing database..."
python3 scripts/setup-db.py

cd ..

# Setup frontend
print_info "Setting up frontend..."

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    print_info "Installing Node.js dependencies..."
    npm install || yarn install || pnpm install
fi

echo ""
echo "================================"
print_status "All services started successfully!"
echo "================================"
echo ""
echo "Access the application:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - ZAP: http://localhost:8080"
echo "  - Locust: http://localhost:8089"
echo ""
echo "Default credentials:"
echo "  - Email: admin@qaplatform.local"
echo "  - Password: admin123"
echo ""
echo "Running application..."
echo ""

# Start the development servers in the background
print_info "Starting backend server (FastAPI)..."
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

print_info "Starting frontend server (Next.js)..."
npm run dev > /dev/null 2>&1 &
FRONTEND_PID=$!

echo ""
print_status "Backend running on http://localhost:8000"
print_status "Frontend running on http://localhost:3000"
echo ""
print_info "Press Ctrl+C to stop all servers"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
