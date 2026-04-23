# Quantum Marketplace

**A mobile-first marketplace platform for community commerce and group ordering**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-orange.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-35495E.svg)](https://www.postgresql.org/)
[![Tests](https://img.shields.io/badge/Tests-Pytest-green.svg)](https://docs.pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Testing](#-testing)
- [Environment Variables](#-environment-variables)
- [Implementation Status](#-implementation-status)
- [Development](#-development)
- [Deployment](#-deployment)
- [Security](#-security)
- [Troubleshooting](#-troubleshooting)

---

## 🔍 Overview

Quantum Marketplace is a secure, scalable marketplace platform designed for:

- **Community commerce** (food pre-orders, local produce, neighborhood groups)
- **Timed order windows** (limited-time sales with auto-closure)
- **Multi-tenant isolation** (marketplace-specific data separation)
- **Admin moderation** (content review, user management)

### Use Cases

- Food vendors offering daily pre-orders
- Local farms selling produce by the box
- Campus groups organizing group purchases
- Neighborhood buying clubs
- Limited-time flash sales

---

## ✨ Features

### 🔐 Authentication & Security
- Email/phone registration with password
- JWT-based authentication (30min access tokens, 7day refresh tokens)
- Password reset via token
- Phone and email verification
- Rate limiting (100 req/5min for standard, 5 req/min for auth)
- Bcrypt password hashing (12 rounds)

### 🏪 Marketplace Management
- Create and manage marketplaces (max 5 per user)
- Unique codes for marketplace access
- Soft delete (preserves audit trail)
- Auto-soft delete on update with status='deleted'
- Enforce marketplace limit at database level

### 👥 Member Management
- Role-based access (owner, buyer)
- Invite/join workflow
- Ban/unban functionality
- View only active members
- Phone numbers visible only to marketplace owners

### 📝 Posts & Orders
- Standard posts (open-ended)
- Timed posts (start_time → end_time windows)
- Image upload support
- Payment method configuration (cash, momo, both)
- Public and hidden orders
- Visibility control (hidden orders show placeholder to non-owners)

### ⏱️ Timed Order System
- Automatic order closure at end_time
- Manual early closure by owner
- Post-closure order summary generation
- Hidden orders: buyer sees "placed an order", owner sees full contents

### 📊 Summary Generation
- Automatically generated when timed post closes
- Public summary (visible orders only, placeholders for hidden)
- Owner summary (full order details)
- Closure type tracked (manual/automatic)

### 👮 Admin Module
- Platform-wide moderation
- User suspension
- Marketplace deactivation
- Full data visibility (bypasses RLS)
- Audit log access

### 📝 Audit Logging
- All user and admin actions logged
- Full data change history
- Actor type, entity type, metadata
- Admin-only access

### 🔒 Security Features
- **Row-Level Security (RLS)**: Per-tenant data isolation
- **SQL injection prevention**: SQLAlchemy ORM
- **Input validation**: Pydantic schemas
- **CORS protection**: Configurable origins
- **Sensitive data masking**: Phone numbers hidden from non-owners

---

## 🏗️ Architecture

### Tech Stack

| Layer | Technology |
|-------|------------|
| **Framework** | FastAPI (Python 3.11+) |
| **Database & Auth** | Supabase (PostgreSQL + Auth + Storage) |
| **Password Hashing** | Bcrypt (passlib) |
| **Testing** | pytest, pytest-asyncio |
| **API Docs** | OpenAPI 3.0, Swagger UI |
| **Caching** | Redis (optional, via aiocache) |

### System Architecture

```
┌─────────────────┐
│   Mobile App    │
│   (Consumers)   │
└────────┬────────┘
         │ HTTPS
         ▼
┌────────────────────────────────────┐
│       FastAPI Application          │
│  ┌────────────────────────────┐   │
│  │   Authentication Layer     │   │
│  │   - JWT validation         │   │
│  │   - Rate limiting          │   │
│  └────────────────────────────┘   │
│  ┌────────────────────────────┐   │
│  │   Business Logic Layer     │   │
│  │   - Services               │   │
│  │   - Repositories           │   │
│  └────────────────────────────┘   │
│  ┌────────────────────────────┐   │
│  │   API Endpoints (REST)     │   │
│  └────────────────────────────┘   │
└──────────────┬─────────────────────┘
               │
    ┌───────────┴───────────┐
    ▼                       ▼
┌─────────┐         ┌───────────┐
│PostgreSQL│         │  Redis    │
│(RLS)     │         │  (Cache)  │
└──────────┘         └───────────┘
```

### Database Schema

See [`database_schema.sql`](/database_schema.sql) for complete schema with:

- 8 tables with proper relationships
- Row-Level Security policies for multi-tenant isolation
- Audit logging triggers
- Soft delete implementation
- Timestamp management
- Constraints (max 5 marketplaces per user)

---

## 📁 Project Structure

```
MarketPlace/
├── src/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py              # Authentication endpoints
│   │   │   ├── marketplace.py       # Marketplace CRUD
│   │   │   ├── post.py              # Posts and orders
│   │   │   ├── images.py            # Image upload endpoints (Supabase Storage)
│   │   │   ├── profiles.py          # User profile endpoints
│   │   │   ├── scheduler.py         # Timed order management
│   │   │   └── admin.py             # Admin endpoints
│   │   └── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py              # App configuration
│   │   └── scheduler_settings.py    # Scheduler settings
│   ├── core/
│   │   ├── __init__.py
│   │   ├── errors.py                # Custom exceptions
│   │   ├── jwt.py                   # JWT token handling
│   │   └── security.py              # Password hashing
│   ├── database/
│   │   ├── __init__.py
│   │   └── session.py               # DB connection pool
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── admin_repository.py      # Admin DB operations
│   │   ├── marketplace_repository.py
│   │   ├── membership_repository.py
│   │   ├── order_repository.py
│   │   ├── post_repository.py
│   │   ├── scheduler_repository.py
│   │   ├── user_repository.py
│   │   └── scheduler/
│   │       └── __init__.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── marketplace.py
│   │   ├── membership.py
│   │   ├── order.py
│   │   ├── post.py
│   │   └── profile.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── marketplace_service.py
│   │   ├── post_service.py
│   │   ├── order_service.py
│   │   └── admin_service.py
│   ├── main.py                      # FastAPI app entry
│   └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── fixtures/
│   │   ├── __init__.py
│   │   ├── base.py                  # Database fixtures
│   │   ├── domain.py                # Domain object fixtures
│   │   └── api.py                   # API client fixtures
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_auth.py
│   │   ├── test_marketplace_module.py
│   │   ├── test_orders_module.py
│   │   ├── test_timed_orders.py
│   │   ├── test_ban_unban.py
│   │   ├── test_marketplace_limit.py
│   │   └── test_admin_module.py
│   └── integration/
│       ├── __init__.py
│       └── test_integration.py
├── api_docs/
│   ├── main.py                      # Swagger UI server
│   ├── openapi.yaml                 # API specification
│   ├── Quantum_Marketplace_API.postman_collection.json
│   ├── validate_spec.py
│   └── README.md
├── database_schema.sql              # PostgreSQL schema with RLS
├── requirements.txt                 # Production dependencies
├── requirements-dev.txt             # Development dependencies
├── pytest.ini                       # Pytest configuration
├── .env.example                     # Environment template
├── AGENTS.md                        # Agent workflow rules
├── IMPLEMENTATION_SUMMARY.md        # Implementation status
├── SCHEMA IMPLEMENTATION.md         # Database details
├── MEMBERSHIP_PERMISSIONS.md        # Permission matrix
├── quantum_marketplace_prd.md       # Full PRD
├── README.md                        # This file
└── validate_schema.sh               # Schema validation script
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Supabase project (https://supabase.com/dashboard)
- Redis (optional, for caching)

### Installation

1. **Clone the repository**

```bash
cd /home/gboateng/Projects/MarketPlace
```

2. **Create Supabase Project**

```bash
# 1. Go to https://supabase.com/dashboard
# 2. Click "New Project"
# 3. Configure project:
#    - Name: quantum-marketplace
#    - Database Password: (generate secure password)
#    - Region: Choose closest to your users
# 4. Wait for provisioning (~2 minutes)
```

3. **Get Supabase Credentials**

```bash
# 1. Navigate to Project Settings > API
# 2. Copy:
#    - Project URL (SUPABASE_URL)
#    - service_role key (SUPABASE_SERVICE_KEY)
#    - anon public key (SUPABASE_ANON_KEY)
```

4. **Set up Database Schema**

```bash
# Option 1: Supabase Dashboard (Recommended)
# 1. Go to SQL Editor in Supabase Dashboard
# 2. Copy and paste database_schema.sql
# 3. Click "Run"

# Option 2: Command line
psql <SUPABASE_URL> -f database_schema.sql
```

5. **Set up environment variables**

```bash
cp .env.example .env
# Edit .env with your Supabase credentials (see Environment Variables section)
```

6. **Create Storage Bucket**

```bash
# 1. Go to Storage in Supabase Dashboard
# 2. Create bucket: marketplace-images
# 3. Set public access for CDN delivery
```

7. **Start the server**

```bash
python -m src
```

The API will be available at `http://localhost:8000`

8. **View API documentation**

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📚 API Documentation

### OpenAPI Specification

The complete API specification is in [`api_docs/openapi.yaml`](api_docs/openapi.yaml).

### Interactive Documentation

```bash
# Start the API
python -m src

# Visit:
# - Swagger UI: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

### Postman Collection

Import the Postman collection to test all endpoints:

```bash
# Import this file:
api_docs/Quantum_Marketplace_API.postman_collection.json
```

### API Endpoints

#### Authentication
- `POST /v1/auth/register` - Register new user
- `POST /v1/auth/login` - Login
- `POST /v1/auth/forgot-password` - Request password reset
- `POST /v1/auth/reset-password` - Reset password with token
- `POST /v1/auth/verify-phone` - Verify phone number
- `POST /v1/auth/verify-email` - Verify email

#### Marketplaces
- `POST /v1/marketplaces` - Create marketplace
- `GET /v1/marketplaces` - List user's marketplaces
- `GET /v1/marketplaces/{id}` - Get marketplace details
- `PUT /v1/marketplaces/{id}` - Update marketplace
- `DELETE /v1/marketplaces/{id}` - Soft delete marketplace
- `POST /v1/marketplaces/{id}/join` - Join marketplace
- `POST /v1/marketplaces/{id}/ban` - Ban user (owner only)
- `POST /v1/marketplaces/{id}/unban` - Unban user (owner only)

#### Posts
- `POST /v1/posts` - Create standard post
- `POST /v1/posts/timed` - Create timed post
- `GET /v1/posts` - List posts in marketplace
- `GET /v1/posts/{id}` - Get post details
- `PUT /v1/posts/{id}` - Update post
- `DELETE /v1/posts/{id}` - Soft delete post

#### Orders
- `POST /v1/orders` - Place order
- `GET /v1/orders` - List orders in post
- `GET /v1/orders/{id}` - Get order details
- `PUT /v1/orders/{id}` - Edit order
- `DELETE /v1/orders/{id}` - Cancel order

#### Admin
- `GET /v1/admin/users` - List all users
- `PUT /v1/admin/users/{id}/suspend` - Suspend user
- `GET /v1/admin/marketplaces` - List all marketplaces
- `PUT /v1/admin/marketplaces/{id}/deactivate` - Deactivate marketplace
- `GET /v1/admin/audit-logs` - View audit logs

See OpenAPI spec for full request/response schemas.

---

## 🗄️ Database Setup

### Using Supabase Dashboard (Recommended)

```bash
# 1. Go to Supabase Dashboard > SQL Editor
# 2. Copy contents of database_schema.sql
# 3. Paste and click "Run"
# 4. Verify tables were created successfully
```

### Using Command Line

```bash
psql <SUPABASE_URL> -f database_schema.sql
```

### Tables

| Table | Description |
|-----|-----------|
| `users` | User accounts (email, phone, password hash) |
| `marketplaces` | Marketplace entities (soft delete support) |
| `marketplace_memberships` | User membership in marketplaces |
| `sale_posts` | Product and order window posts |
| `orders` | Customer orders (public/hidden visibility) |
| `summary_posts` | Generated order summaries |
| `admins` | Admin accounts (bypass RLS) |
| `audit_logs` | Change history (actor, action, metadata) |

### Key Constraints

- **Max 5 active marketplaces per user** (enforced by Supabase trigger)
- **Soft delete** (status='deleted' + deleted_at timestamp)
- **RLS policies** (tenant isolation - managed via Supabase)
- **Foreign key indexes** (automatic in PostgreSQL)
- **Timestamp triggers** (auto-update updated_at)

### RLS Policies

Managed via Supabase dashboard:

- Users can only access their own profile
- Marketplace owners can access their marketplaces
- Members can access their marketplace's data
- Order visibility: public orders visible to members, hidden orders only to owners
- Admins bypass RLS (full access)

See [`database_schema.sql`](database_schema.sql) for complete policy definitions.

---

## 🧪 Testing

### Run Tests

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# View all test files
pytest --collect-only

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=term-missing --cov-report=html

# Run specific test module
pytest tests/unit/test_auth.py

# Run with verbose output
pytest -v

# Stop on first failure
pytest --maxfail=1
```

### Test Types

- **Unit tests** (`tests/unit/`) - Individual component tests
- **Integration tests** (`tests/integration/`) - Full workflow tests
- **RLS policy tests** - Security policy verification
- **Timed order tests** - Closure and summary generation
- **Membership tests** - Ban/unban and permission checks

### Test Coverage

Target: >80% code coverage

```bash
pytest --cov=. --cov-report=term-missing
```

---

## ⚙️ Environment Variables

Create a `.env` file with:

```bash
# Application
APP_NAME="Quantum Marketplace"
ENVIRONMENT=development
DEBUG=true
APP_VERSION=1.0.0

# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_STORAGE_BUCKET=marketplace-images

# Optional: S3-compatible mode (if using boto3 directly)
# SUPABASE_S3_ENDPOINT=https://svjgeaiowrfwoqmbxhzf.storage.supabase.co/storage/v1/s3
# SUPABASE_USE_S3_COMPATIBLE_MODE=false

# JWT
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Rate Limiting
RATE_LIMIT_STANDARD=100
RATE_LIMIT_WINDOW_STANDARD=300
RATE_LIMIT_AUTH=5
RATE_LIMIT_WINDOW_AUTH=60
```

### Required Supabase Variables

- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_SERVICE_KEY` - Service role key for server-side operations
- `SUPABASE_STORAGE_BUCKET` - Storage bucket name for image uploads
- `JWT_SECRET_KEY` - Secret for JWT signing (use strong random key)

### Optional Supabase Variables

- `SUPABASE_ANON_KEY` - Anonymous key for client-side operations
- `SUPABASE_S3_ENDPOINT` - S3-compatible endpoint (default: Supabase default)
- `SUPABASE_USE_S3_COMPATIBLE_MODE` - Use boto3 with S3 endpoint (default: false)
- `ENVIRONMENT` - development/staging/production (default: development)
- `DEBUG` - Enable debug mode (default: false in production)
- `RATE_LIMIT_*` - Rate limiting configuration

## 🔧 Supabase Storage Configuration

### Storage Modes

The application supports two storage modes:

#### Default Mode (Supabase Storage SDK - Recommended)

```python
# Uses Supabase Python SDK
# No S3 endpoints needed
# Automatic CDN delivery
SUPABASE_USE_S3_COMPATIBLE_MODE=false (default)
```

**Advantages:**
- Simpler setup - no additional configuration
- Automatic CDN delivery
- Native RLS integration
- Official Supabase client support

#### S3-Compatible Mode (boto3)

```python
# Uses boto3 with S3 endpoint
# Enable in environment:
SUPABASE_USE_S3_COMPATIBLE_MODE=true
SUPABASE_S3_ENDPOINT=https://svjgeaiowrfwoqmbxhzf.storage.supabase.co/storage/v1/s3
```

**Configuration Example:**

```python
import boto3

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("SUPABASE_S3_ENDPOINT"),
    aws_access_key_id=os.getenv("SUPABASE_SERVICE_KEY"),
    aws_secret_access_key="",
    region_name="us-east-1",
)
```

**Use Cases:**
- Existing S3 workflows
- Custom S3-compatible tools
- Migration from AWS S3

### Storage Setup in Supabase

1. **Create Storage Bucket**

```bash
# 1. Go to Storage in Supabase Dashboard
# 2. Click "Create Bucket"
# 3. Name: marketplace-images
# 4. Set public access for CDN delivery
```

2. **Configure Bucket Rules**

```bash
# Maximum file size: 5MB
# Allowed file types: image/jpeg, image/png, image/gif, image/webp
```

3. **CDN URLs**

```python
# Files are automatically served via CDN
# URL format:
https://your-project.supabase.co/storage/v1/object/public/{bucket}/{path}

# Example:
https://your-project.supabase.co/storage/v1/object/public/marketplace-images/products/tomatoes.jpg
```



### Upload Flow

```
1. Frontend selects image file
2. Upload to /storage/v1/object/marketplace-images/ endpoint
3. Supabase stores file in bucket
4. Return file URL (CDN access)
5. Use CDN URL in post images
```

### CDN Access

Files uploaded to Supabase Storage are automatically served via CDN:

```
URL Format: https://your-project.supabase.co/storage/v1/object/public/{bucket}/{path}

Example: https://your-project.supabase.co/storage/v1/object/public/marketplace-images/products/tomatoes.jpg
```

### Upload Example

```python
from supabase import create_client

supabase = create_client(url, key)

# Upload file
with open("tomatoes.jpg", "rb") as file:
    supabase.storage.from_("marketplace-images").upload(
        "products/tomatoes.jpg", file
    )

# Get public URL
url = supabase.storage.from_("marketplace-images").get_public_url("products/tomatoes.jpg")
```

## ✅ Implementation Status

### Complete (100%)

| Module | Status | Details |
|--------|--------|---------|
| ✅ Database Schema | Complete | PostgreSQL 15+ with RLS policies |
| ✅ Auth Module | Complete | Register, login, password reset, verification |
| ✅ Marketplace Module | Complete | CRUD, join, ban/unban, delete |
| ✅ Membership Module | Complete | Roles, permissions, status management |
| ✅ Posts Module | Complete | Standard/timed posts, images, visibility |
| ✅ Orders Module | Complete | Place, edit, cancel, visibility control |
| ✅ Scheduler | Complete | Timed order auto-closure, summary generation |
| ✅ Admin Module | Complete | Moderation, user management, audit logs |
| ✅ Tests | Complete | Unit, integration, RLS tests |
| ✅ API Docs | Complete | OpenAPI spec, Swagger UI, Postman collection |

### Implementation Order (PRD Section 15.11)

1. ✅ Database schema
2. ✅ Auth module
3. ✅ Marketplace module
4. ✅ Membership & permissions
5. ✅ Posts module
6. ✅ Orders module
7. ✅ Scheduler
8. ✅ Admin module
9. ✅ Tests
10. ✅ API documentation

---

## 🛠️ Development

### Code Style

- **Naming**: snake_case for database/columns, PascalCase for classes
- **Type hints**: Required (Python 3.11+)
- **Documentation**: Docstrings for all public functions
- **Error handling**: Custom exceptions from `core/errors.py`

### Available Commands

```bash
# Run server
python -m src

# Run linter
ruff check src/

# Run formatter
ruff format src/

# Type check
mypy src/

# Generate schema diagram
# (requires graphviz)
dot -Tpng database_schema.dot -o database_schema.png
```

### Adding New Features

1. Update `database_schema.sql` with new tables/columns
2. Run migrations with Alembic
3. Add Pydantic schemas in `src/schemas/`
4. Add repository methods in `src/repositories/`
5. Add service logic in `src/services/`
6. Add API endpoints in `src/api/v1/`
7. Write tests in `tests/unit/` or `tests/integration/`
8. Update OpenAPI spec in `api_docs/openapi.yaml`

---

## 🚢 Deployment

### Docker (Recommended)

Supabase configuration is required via environment variables:

```bash
# Build image
docker build -f api_docs/Dockerfile -t quantum-marketplace .

# Run container with Supabase environment variables
docker run -p 8000:8000 \
  -e SUPABASE_URL=https://your-project.supabase.co \
  -e SUPABASE_SERVICE_KEY=your-service-key \
  -e SUPABASE_STORAGE_BUCKET=marketplace-images \
  -e JWT_SECRET_KEY=your-secret-key \
  quantum-marketplace
```

### Production Checklist

- [ ] Set `DEBUG=false`
- [ ] Use strong `JWT_SECRET_KEY`
- [ ] Configure CORS origins
- [ ] Enable HTTPS
- [ ] Set up log rotation
- [ ] Configure database backup (Supabase has automated backups)
- [ ] Enable rate limiting
- [ ] Set up monitoring/alerting
- [ ] Verify Supabase RLS policies are enabled
- [ ] Test image uploads to Supabase Storage

## 🔧 Deployment Checklist
- [ ] Use strong `JWT_SECRET_KEY`
- [ ] Configure CORS origins
- [ ] Enable HTTPS
- [ ] Set up log rotation
- [ ] Configure database backup
- [ ] Enable rate limiting
- [ ] Set up monitoring/alerting

### Environment Setup

```bash
# Production environment
ENVIRONMENT=production
DEBUG=false
```

---

## 🔒 Security

### Security Features

- **RLS policies**: Per-tenant data isolation
- **Password hashing**: Bcrypt (12 rounds)
- **JWT authentication**: Access + refresh tokens
- **Rate limiting**: Prevent brute force attacks
- **SQL injection prevention**: SQLAlchemy ORM
- **Input validation**: Pydantic schemas
- **CORS protection**: Configurable origins

### Sensitive Data

- Never commit `.env` file
- Use environment variables for secrets
- Rotate JWT_SECRET_KEY periodically
- Audit log access for admins only

### Best Practices

- Never expose database credentials
- Use SSL/TLS in production
- Regular security audits
- Update dependencies regularly
- Monitor authentication failures

---

## 🐛 Troubleshooting

### Common Issues

**Supabase connection errors**

```bash
# Verify Supabase environment variables
grep SUPABASE_URL .env
grep SUPABASE_SERVICE_KEY .env

# Test connection
python -c "from supabase import create_client; create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_KEY'))"
```

** Database connection errors**

```bash
# Check Supabase is accessible
curl https://your-project.supabase.co/rest/v1/ -H "apikey: your-key"

# Verify connection string
echo $SUPABASE_URL

# Check RLS policies
# Go to Supabase Dashboard > SQL Editor
# Run: SELECT * FROM pg_policies;
```

** Authentication errors**

```bash
# Check JWT_SECRET_KEY is set
grep JWT_SECRET_KEY .env

# Verify token generation
python -c "from src.core.jwt import create_access_token; print(create_access_token(1))"
```

** Tests failing**

```bash
# Ensure test database exists in Supabase
# Go to Supabase Dashboard > SQL Editor
# Run: CREATE DATABASE test_quantum_marketplace;

# Run tests with verbose output
pytest -v --tb=short

# Check fixture setup
pytest tests/conftest.py --collect-only
```

** Schema validation errors**

```bash
# Validate schema
bash validate_schema.sh

# Check RLS policies in Supabase
# Go to Supabase Dashboard > SQL Editor
# Run: SELECT tablename, policyname FROM pg_policies;
```

### Debug Mode

```bash
# Enable debug logging
export DEBUG=true
python -m src
```

---

## 🤝 Contributing

1. Follow the implementation order (PRD Section 15.11)
2. Write tests for new features
3. Update API documentation
4. Run linters before committing
5. Test RLS policies for security

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

---

## 📞 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the API documentation
3. Run tests to verify setup
4. Check the PRD for requirements
5. Supabase docs: https://supabase.com/docs

---

## 🗺️ Roadmap

- [ ] Email notifications
- [ ] Image optimization
- [ ] Webhook support
- [ ] SMS verification
- [ ] Multi-language support
- [ ] Analytics dashboard

---

**Built with FastAPI and Supabase** 🚀
