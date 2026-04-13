# API Examples - QA Security Platform

This document provides practical examples for using the QA Security Platform API.

## Base URL

```
http://localhost:8000
```

## Authentication

All requests (except login/register) require a JWT token in the Authorization header:

```
Authorization: Bearer YOUR_JWT_TOKEN
```

---

## Authentication Endpoints

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123!",
    "full_name": "John Doe"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "analyst",
    "is_active": true,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@qaplatform.local",
    "password": "admin123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "email": "admin@qaplatform.local",
    "full_name": "Admin User",
    "role": "admin",
    "is_active": true,
    "created_at": "2024-01-15T09:00:00Z",
    "updated_at": "2024-01-15T09:00:00Z"
  }
}
```

### 3. Verify Token

```bash
curl -X POST http://localhost:8000/api/auth/verify-token \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

**Response:**
```json
{
  "valid": true,
  "user_id": "550e8400-e29b-41d4-a716-446655440001",
  "email": "admin@qaplatform.local",
  "role": "admin"
}
```

---

## Project Management

### 1. Create a Project

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Banking App QA",
    "description": "Security testing for banking application",
    "target_url": "http://banking-app.local:8000"
  }'
```

**Response:**
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "name": "Banking App QA",
  "description": "Security testing for banking application",
  "target_url": "http://banking-app.local:8000",
  "owner_id": "550e8400-e29b-41d4-a716-446655440001",
  "status": "active",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### 2. List Projects

```bash
curl -X GET http://localhost:8000/api/projects \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
[
  {
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "Banking App QA",
    "description": "Security testing for banking application",
    "target_url": "http://banking-app.local:8000",
    "owner_id": "550e8400-e29b-41d4-a716-446655440001",
    "status": "active",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

### 3. Get Project Details

```bash
curl -X GET http://localhost:8000/api/projects/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "name": "Banking App QA",
  "description": "Security testing for banking application",
  "target_url": "http://banking-app.local:8000",
  "owner_id": "550e8400-e29b-41d4-a716-446655440001",
  "status": "active",
  "credentials_count": 2,
  "last_scan_date": "2024-01-15T11:00:00Z",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### 4. Update Project

```bash
curl -X PUT http://localhost:8000/api/projects/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Banking App QA - Updated",
    "status": "active"
  }'
```

### 5. Delete Project

```bash
curl -X DELETE http://localhost:8000/api/projects/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Credential Management

### 1. Create Credential

```bash
curl -X POST http://localhost:8000/api/credentials/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "credential_name": "admin_account",
    "credential_type": "basic",
    "value": "admin_username:admin_password"
  }'
```

**Response:**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "credential_name": "admin_account",
  "credential_type": "basic",
  "created_at": "2024-01-15T10:45:00Z",
  "updated_at": "2024-01-15T10:45:00Z"
}
```

### 2. List Credentials

```bash
curl -X GET http://localhost:8000/api/credentials/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. Decrypt Credential

```bash
curl -X GET http://localhost:8000/api/credentials/660e8400-e29b-41d4-a716-446655440000/770e8400-e29b-41d4-a716-446655440000/decrypt \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "credential_id": "770e8400-e29b-41d4-a716-446655440000",
  "credential_name": "admin_account",
  "credential_type": "basic",
  "value": "admin_username:admin_password"
}
```

### 4. Delete Credential

```bash
curl -X DELETE http://localhost:8000/api/credentials/660e8400-e29b-41d4-a716-446655440000/770e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Security Scanning

### 1. Start ZAP Scan

```bash
curl -X POST http://localhost:8000/api/scans/zap/start \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "660e8400-e29b-41d4-a716-446655440000",
    "target_url": "http://banking-app.local:8000",
    "scan_name": "Full Security Scan",
    "credential_id": "770e8400-e29b-41d4-a716-446655440000"
  }'
```

**Response:**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "scan_type": "zap",
  "scan_name": "Full Security Scan",
  "target_url": "http://banking-app.local:8000",
  "status": "in_progress",
  "scan_date": "2024-01-15T11:00:00Z",
  "created_at": "2024-01-15T11:00:00Z",
  "vulnerability_count": 0,
  "critical_count": 0,
  "high_count": 0,
  "medium_count": 0,
  "low_count": 0
}
```

### 2. Start Locust Load Test

```bash
curl -X POST http://localhost:8000/api/scans/locust/start \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "660e8400-e29b-41d4-a716-446655440000",
    "target_url": "http://banking-app.local:8000",
    "scan_name": "Load Test - 100 Users",
    "load_test_users": 100,
    "load_test_spawn_rate": 10,
    "load_test_duration": 300
  }'
```

**Response:**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "scan_type": "locust",
  "scan_name": "Load Test - 100 Users",
  "target_url": "http://banking-app.local:8000",
  "status": "in_progress",
  "scan_date": "2024-01-15T11:05:00Z",
  "created_at": "2024-01-15T11:05:00Z",
  "load_test_users": 100,
  "load_test_duration": 300
}
```

### 3. Get Scan Status

```bash
curl -X GET http://localhost:8000/api/scans/880e8400-e29b-41d4-a716-446655440000/status \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "scan_id": "880e8400-e29b-41d4-a716-446655440000",
  "status": "in_progress",
  "progress_percent": 45,
  "execution_time_seconds": 180
}
```

### 4. Get Scan Results

```bash
curl -X GET http://localhost:8000/api/scans/880e8400-e29b-41d4-a716-446655440000/results \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "scan_type": "zap",
  "scan_name": "Full Security Scan",
  "target_url": "http://banking-app.local:8000",
  "status": "completed",
  "scan_date": "2024-01-15T11:00:00Z",
  "created_at": "2024-01-15T11:00:00Z",
  "completed_at": "2024-01-15T12:00:00Z",
  "execution_time_seconds": 3600,
  "vulnerability_count": 12,
  "critical_count": 2,
  "high_count": 5,
  "medium_count": 3,
  "low_count": 2,
  "vulnerabilities_json": [
    {
      "id": "40019",
      "name": "SQL Injection",
      "severity": "CRITICAL",
      "description": "SQL Injection vulnerability found",
      "url": "http://banking-app.local:8000/api/login",
      "evidence": "parameter=SELECT+*+FROM+users--",
      "cwe": "CWE-89",
      "cve": "CVE-2024-1234"
    }
  ]
}
```

---

## Advanced Examples

### Using with Python Requests

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Login
login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={
        "email": "admin@qaplatform.local",
        "password": "admin123"
    }
)
token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Create project
project = requests.post(
    f"{BASE_URL}/api/projects",
    headers=headers,
    json={
        "name": "My Test Project",
        "target_url": "http://localhost:3000"
    }
).json()

project_id = project["id"]

# Start scan
scan = requests.post(
    f"{BASE_URL}/api/scans/zap/start",
    headers=headers,
    json={
        "project_id": project_id,
        "target_url": "http://localhost:3000",
        "scan_name": "Initial Scan"
    }
).json()

scan_id = scan["id"]

# Monitor scan progress
import time
while True:
    status = requests.get(
        f"{BASE_URL}/api/scans/{scan_id}/status",
        headers=headers
    ).json()
    print(f"Progress: {status['progress_percent']}%")
    
    if status['status'] == 'completed':
        break
    
    time.sleep(10)

# Get results
results = requests.get(
    f"{BASE_URL}/api/scans/{scan_id}/results",
    headers=headers
).json()

print(json.dumps(results, indent=2))
```

### Using with Curl (Bash Script)

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"
EMAIL="admin@qaplatform.local"
PASSWORD="admin123"

# Login and extract token
TOKEN=$(curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}" \
  | jq -r '.access_token')

echo "Token: $TOKEN"

# Create project
PROJECT=$(curl -s -X POST "$BASE_URL/api/projects" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Project",
    "target_url": "http://localhost:3000"
  }' | jq '.id')

echo "Project: $PROJECT"

# Start scan
SCAN=$(curl -s -X POST "$BASE_URL/api/scans/zap/start" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"project_id\": \"$PROJECT\",
    \"target_url\": \"http://localhost:3000\",
    \"scan_name\": \"My Scan\"
  }" | jq '.id')

echo "Scan: $SCAN"

# Monitor progress
for i in {1..60}; do
  STATUS=$(curl -s -X GET "$BASE_URL/api/scans/$SCAN/status" \
    -H "Authorization: Bearer $TOKEN" | jq '.progress_percent')
  
  echo "Progress: $STATUS%"
  
  if [ "$STATUS" == "100" ]; then
    break
  fi
  
  sleep 10
done

# Get results
curl -s -X GET "$BASE_URL/api/scans/$SCAN/results" \
  -H "Authorization: Bearer $TOKEN" | jq '.'
```

---

## Error Handling

### Common Error Responses

#### 401 Unauthorized
```json
{
  "detail": "Invalid token"
}
```

#### 404 Not Found
```json
{
  "detail": "Project not found"
}
```

#### 400 Bad Request
```json
{
  "detail": "Email already registered"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting (Future)

Currently not implemented, but will be added in v0.2.0.

---

## Webhooks (Future)

Webhook support will be added in v0.2.0 for real-time notifications.

---

## API Documentation

For complete API documentation with all endpoints, visit:
```
http://localhost:8000/docs
```

This provides an interactive Swagger UI for testing all endpoints.
