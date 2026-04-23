# Quantum Marketplace - Auth Module

## Overview
Authentication module for Quantum Marketplace with JWT tokens, bcrypt password hashing, and rate limiting.

## Features
- User registration with email and phone verification
- Login with email or phone number
- Password reset functionality
- Rate limiting on auth endpoints
- JWT access + refresh token rotation
- Bcrypt password hashing

## Endpoints

### POST /auth/register
Register a new user.

**Request Body:**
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
Login with email or phone number + password.

**Request Body:**
```json
{
  "identifier": "john@example.com",
  "password": "securePassword123"
}
```

### POST /auth/forgot-password
Request password reset.

**Request Body:**
```json
{
  "identifier": "john@example.com"
}
```

### POST /auth/reset-password
Reset password with token.

**Request Body:**
```json
{
  "token": "eyJ...",
  "new_password": "newSecurePassword123"
}
```

### POST /auth/verify-phone
Verify phone number with OTP.

**Request Body:**
```json
{
  "phone_number": "+233555123456",
  "otp": "123456"
}
```

### POST /auth/verify-email
Verify email with token.

**Request Body:**
```json
{
  "email": "john@example.com",
  "token": "eyJ..."
}
```

## Setup

### Environment Variables
Create `.env` file:
```
DATABASE_URL=postgresql://localhost:5432/quantum_marketplace
JWT_SECRET_KEY=your-secret-key-change-in-production
ENVIRONMENT=development
DEBUG=true
```

### Installation
```bash
pip install -r requirements.txt
```

### Database Setup
Run migrations:
```bash
alembic upgrade head
```

### Run Server
```bash
python -m src
# or
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure
```
src/
├── api/
│   └── v1/
│       └── auth.py          # Auth endpoints
├── core/
│   ├── errors.py           # Custom exceptions
│   ├── jwt.py              # Token generation/verification
│   └── security.py         # Password hashing
├── database/
│   └── session.py          # DB connection
├── middleware/
│   └── rate_limit.py       # Rate limiting
├── models/
│   └── user.py             # SQLAlchemy model
├── repositories/
│   └── user_repository.py  # DB operations
├── schemas/
│   └── auth.py             # Pydantic schemas
├── services/
│   └── auth_service.py     # Business logic
├── config/
│   └── settings.py         # Configuration
└── main.py                 # FastAPI app
```

## Security Features
- Passwords hashed with bcrypt (rounds=12)
- JWT tokens with configurable expiry
- Rate limiting (100 requests per 5 minutes per IP)
- Email/phone uniqueness enforced
- Status-based account locking

## License
MIT
