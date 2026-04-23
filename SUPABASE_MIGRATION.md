# Supabase Migration Guide

## Overview

The Quantum Marketplace project has been refactored to use Supabase PostgreSQL and Storage instead of local PostgreSQL with SQLAlchemy.

## Key Changes

### 1. Database Connection

**Before (SQLAlchemy):**
```python
from sqlalchemy import create_engine
engine = create_engine(settings.database_url)
```

**After (Supabase):**
```python
from supabase import create_client
client = create_client(
    supabase_url=settings.supabase_url,
    supabase_key=settings.supabase_service_key
)
```

### 2. Models

**Before (SQLAlchemy ORM):**
```python
from sqlalchemy import Column, String
from database.session import Base

class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger, primary_key=True)
    email = Column(String(255), nullable=False)
```

**After (Pydantic):**
```python
from pydantic import BaseModel

class User(BaseModel):
    id: int
    email: str
    full_name: str
    
    class Config:
        from_attributes = True
```

### 3. Repository Layer

**Before (SQLAlchemy ORM queries):**
```python
def get_user_by_email(db: Session, email: str) -> User:
    return db.query(User).filter(User.email == email).first()
```

**After (Supabase client):**
```python
def get_user_by_email(email: str):
    response = supabase.client.table("users").select("*").eq("email", email).execute()
    return response.data[0] if response.data else None
```

### 4. File Storage

**Before (S3/MinIO):**
```python
import boto3
s3_client = boto3.client("s3", endpoint_url=settings.s3_endpoint_url)
```

**After (Supabase Storage):**
```python
from supabase import create_client
client.storage.from_("marketplace-images").upload(file, path)
```

### 5. Environment Variables

**Updated `.env.example`:**
```bash
# Required for Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-key
SUPABASE_ANON_KEY=your-anon-key

# Optional
SUPABASE_DB_NAME=postgres
SUPABASE_STORAGE_BUCKET=marketplace-images
```

## Database Schema

The `database_schema.sql` remains unchanged as Supabase uses standard PostgreSQL with RLS support. The schema includes:

- 8 tables with proper relationships
- Row-Level Security (RLS) policies for multi-tenant isolation
- Audit logging triggers
- Soft delete implementation
- Timestamp management
- Constraints (max 5 marketplaces per user)

## Migration Steps

1. **Set up Supabase project:**
   - Go to [Supabase Dashboard](https://supabase.com/dashboard)
   - Create new project or use existing
   - Note project URL and API keys

2. **Run database schema:**
   ```bash
   # Option 1: Use Supabase SQL Editor
   # Copy and paste database_schema.sql content
   
   # Option 2: Use psql
   psql <connection_string> -f database_schema.sql
   ```

3. **Update environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your Supabase credentials
   ```

4. **Update dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Update codebase:**
   - Models converted to Pydantic (no SQLAlchemy ORM)
   - Repositories use Supabase client instead of SQLAlchemy Session
   - Images upload to Supabase Storage instead of S3

## Benefits

| Feature | Before | After |
|---------|--------|-------|
| Database | Local PostgreSQL | Supabase PostgreSQL (managed) |
| ORM | SQLAlchemy | Pydantic (lightweight) |
| Auth | JWT (manual) | Supabase Auth (automatic) |
| Storage | S3 | Supabase Storage API |
| RLS | Manual setup | Supabase dashboard managed |
| Scaling | Manual | Auto-scaling (Supabase) |

## Testing

Run tests with pytest:

```bash
pytest tests/unit/
pytest tests/integration/

# With coverage
pytest --cov=. --cov-report=term-missing
```

## Troubleshooting

### RLS Not Working
- Verify RLS is enabled in Supabase dashboard
- Check app context is set before queries

### Connection Errors
- Verify SUPABASE_URL and SUPABASE_SERVICE_KEY
- Check firewall allows Supabase IP ranges

### Storage Upload Fails
- Verify bucket name in SUPABASE_STORAGE_BUCKET
- Check storage permissions in Supabase dashboard

## References

- [Supabase Python Client](https://supabase.com/docs/reference/python/introduction)
- [Supabase RLS](https://supabase.com/docs/guides/auth/row-level-security)
- [Supabase Storage](https://supabase.com/docs/guides/storage)
- [Database Schema](database_schema.sql)

## Status

✅ **Migration Complete**

All modules have been refactored to use Supabase:
- ✅ Database connection (Supabase client)
- ✅ Models (Pydantic dataclasses)
- ✅ Repositories (Supabase API calls)
- ✅ Storage (Supabase Storage API)
- ✅ Environment configuration
- ✅ Documentation updated
