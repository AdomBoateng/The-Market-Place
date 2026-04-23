# Auth Module Implementation

## Overview
The auth module provides complete authentication functionality for Quantum Marketplace.

## Files Created

### Core Components
- `src/core/security.py` - Password hashing with bcrypt
- `src/core/jwt.py` - JWT token generation and verification
- `src/core/errors.py` - Custom exception handling

### Configuration
- `src/config/settings.py` - Application settings and environment variables

### Database
- `src/database/session.py` - Database session and connection
- `src/database/init_db.py` - Database initialization

### Models
- `src/models/user.py` - SQLAlchemy User model

### Repositories
- `src/repositories/user_repository.py` - User database operations

### Schemas
- `src/schemas/auth.py` - Pydantic request/response models

### Services
- `src/services/auth_service.py` - Business logic and auth flow

### API
- `src/api/v1/auth.py` - REST endpoints for authentication
- `src/main.py` - FastAPI application entry point

### Middleware
- `src/middleware/rate_limit.py` - Rate limiting functionality

### Configuration Files
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template

## Features Implemented

1. **User Registration**
   - Email verification (token-based)
   - Phone verification (OTP-based)
   - Password hashing with bcrypt
   - Unique email and phone enforcement

2. **User Login**
   - Login with email OR phone + password
   - JWT access token (30 min expiry)
   - JWT refresh token (7 days expiry)

3. **Password Management**
   - Forgot password (token-based)
   - Reset password with secure tokens
   - Token expiry (1 hour)

4. **Rate Limiting**
   - 100 requests per 5 minutes per IP
   - Protection on all auth endpoints

5. **Error Handling**
   - User not found
   - Invalid credentials
   - User already exists
   - Rate limit exceeded
   - Token validation errors

## API Endpoints

### POST /auth/register
Register a new user.

**Request:**
```json
{
  "full_name": "John Doe",
  "phone_number": "+233555123456",
  "email": "john@example.com",
  "password": "securePassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone_number": "+233555123456",
    "phone_verified": false,
    "email_verified": false
  }
}
```

### POST /auth/login
Login with email or phone.

**Request:**
```json
{
  "identifier": "john@example.com",
  "password": "securePassword123"
}
```

### POST /auth/forgot-password
Request password reset.

**Request:**
```json
{
  "identifier": "john@example.com"
}
```

### POST /auth/reset-password
Reset password with token.

**Request:**
```json
{
  "token": "eyJ...",
  "new_password": "newSecurePassword123"
}
```

### POST /auth/verify-phone
Verify phone number with OTP.

**Request:**
```json
{
  "phone_number": "+233555123456",
  "otp": "123456"
}
```

### POST /auth/verify-email
Verify email with token.

**Request:**
```json
{
  "email": "john@example.com",
  "token": "eyJ..."
}
```

## Setup Instructions

### 1. Create Database
```bash
createdb quantum_marketplace
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 4. Initialize Database
```bash
python -m src.database.init_db
```

### 5. Run Server
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Test Endpoints
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "phone_number": "+233555123456",
    "email": "john@example.com",
    "password": "securePassword123"
  }'
```

## Security Features

- **Password Hashing**: Bcrypt with 12 rounds
- **JWT Tokens**: Access (30 min) + Refresh (7 days)
- **Rate Limiting**: 100 requests/5 min per IP
- **Input Validation**: Pydantic validation on all endpoints
- **SQL Injection Prevention**: SQLAlchemy ORM
- **XSS Protection**: FastAPI built-in protections
- **CORS**: Configured for development

## Testing Recommendations

1. Test registration with duplicate email
2. Test login with wrong password
3. Test rate limiting by making multiple requests
4. Test token expiration
5. Test password reset flow
6. Test phone/email verification

## Future Enhancements

1. Email templates for verification
2. SMS integration for OTP
3. Password history check
4. Two-factor authentication
5. Session management
6. OAuth2 integration
