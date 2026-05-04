# Quantum Marketplace - AGENTS.md

## Current State
✅ **Development complete** (FastAPI + Supabase PostgreSQL)  
See `README.md` for full feature list and API endpoints.

---

## 🔧 Quick Setup

### 1. Environment Variables (required)
```bash
# Always copy and edit before running
cp .env.example .env

# Required variables (get from Supabase Dashboard > Project Settings > API):
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
SUPABASE_ANON_KEY=your-anon-key
JWT_SECRET_KEY=change-me-in-production
```

### 2. Database Setup
```bash
# 1. Go to Supabase Dashboard > SQL Editor
# 2. Paste contents of database_schema.sql
# 3. Run (all 626 lines)
# 4. Verify tables created: SELECT table_name FROM information_schema...
```

### 3. Start Development Server
```bash
python -m src  # Runs on http://localhost:8000
```

---

## 🚨 Critical Constraints (PRD Sections 10, 15)

### Must-Implement Rules
1. **Max 5 marketplaces per user** - Enforced by database trigger `check_marketplace_limit_trigger`
2. **Soft deletes only** - `marketplaces.status='deleted'` + `deleted_at` timestamp
3. **Hidden orders** - Public summary shows "has placed an order", owner sees full details
4. **Timed orders** - Auto-close at `end_time`, generate summary, never accept new orders
5. **Phone privacy** - Visible only to marketplace owners (RLS enforces)
6. **RLS context** - Set before queries: `set app.current_user_id = '<user_id>'`

---

## 📂 Project Structure (Key Directories)

```
src/
├── api/v1/          # FastAPI endpoints (auth, marketplace, post, orders, admin)
├── services/        # Business logic (one per domain)
├── repositories/    # Database access (Supabase client, NOT SQLAlchemy)
├── schemas/         # Pydantic models (request/response validation)
├── models/          # Domain models (dataclasses, no SQL ORM)
├── middleware/      # Rate limiting, permissions, admin auth
├── core/            # JWT, security helpers, custom errors
├── config/          # Settings (Pydantic settings, read from .env)
└── database/        # Supabase session management

tests/
├── unit/            # Unit tests (mock dependencies)
└── integration/     # Full workflow tests (require database)

supabase/
└── SETUP_GUIDE.md   # Step-by-step Supabase configuration
```

---

## 📋 Implementation Status

✅ **100% Complete** (all modules implemented):
- Database schema (8 tables, RLS policies, triggers)
- Auth module (register, login, password reset, OTP)
- Marketplace module (CRUD, join, ban/unban, soft delete)
- Membership module (owner/buyer roles, permissions)
- Posts module (standard/timed, images, visibility)
- Orders module (public/hidden, edit/cancel, status tracking)
- Scheduler (timed order auto-close, summary generation)
- Admin module (moderation, suspend users/deactivate marketplaces)
- Tests (unit, integration, RLS policy tests)
- API documentation (OpenAPI, Swagger UI, Postman collection)

✅ **Security Fixes Applied**:
- JWT tokens now use proper token generation instead of password hashes
- RLS context injection in all repository queries
- CORS restricted to configurable origins
- SQL time functions use proper datetime objects

---

## 🔧 Code Quality Fixes Applied

### ✅ Lint Fixes
- Removed unused imports in all `src/api/v1/*.py` files

### ✅ Pagination Added
- All list endpoints now support `limit` and `offset` parameters
- Updated repositories to support pagination with `range()` calls

### ✅ Sync to Async Conversion
- All repository methods converted to `async def` with `await` on Supabase calls
- Updated services and API endpoints to `await` repository calls

### ✅ Redis Rate Limiting
- Replaced in-memory rate limiting with Redis-based distributed rate limiting
- Added `redis_url` to settings and updated middleware to use INCR/EXPIRE

### ✅ Integration Tests
- Created `tests/integration/test_timed_orders_workflows.py` for timed orders workflow
- Tests cover: user registration, marketplace creation, timed post, order placement, auto-closure, summary generation

---

## 🧪 Testing

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run specific module
pytest tests/unit/test_auth.py

# With coverage
pytest --cov=. --cov-report=term-missing

# Run RLS-specific tests
pytest tests/unit/test_rls_policies.py

# Test timed order workflow
pytest tests/integration/test_timed_orders_workflows.py
```

**Note:** Tests require a separate test database:
```sql
CREATE DATABASE test_quantum_marketplace;
```

---

## 🛠️ Database Commands (Supabase)

### Set RLS Context (required before queries)
```sql
set app.current_user_id = '123';
```

### Verify RLS is working
```sql
set app.current_user_id = '123';
SELECT * FROM users;  -- Should return only current user
```

### Check marketplace limit (max 5)
```sql
SELECT count(*) FROM marketplaces WHERE owner_id = 1 AND status != 'deleted';
-- Should return < 5 before insert, raise exception if >= 5
```

---

## 🚀 Deployment Checklist

- [ ] Set `JWT_SECRET_KEY` to strong random value
- [ ] Configure CORS origins (not `*` in production)
- [ ] Enable HTTPS (Supabase handles SSL)
- [ ] Run database migrations (Supabase SQL Editor)
- [ ] Set up Supabase Storage bucket: `marketplace-images`
- [ ] Configure environment variables (no `.env` in repo)
- [ ] Test image uploads to Supabase Storage
- [ ] Verify RLS policies enable on all tenant-scoped tables
- [ ] Test with real Supabase project (not local dev)

---

## 📚 Key Reference Files

| File | Purpose |
|------|---------|
| `database_schema.sql` | PostgreSQL schema with RLS policies (626 lines) |
| `QUICK QUERY GUIDE.md` | Common SQL operations and query patterns |
| `SCHEMA IMPLEMENTATION.md` | Schema details and Supabase migration guide |
| `MEMBERSHIP_PERMISSIONS.md` | RBAC system and permission checks |
| `OTP_SERVICE.md` | SMS/email verification setup |
| `src/scheduler/README.md` | Background job scheduler docs |

---

## 🎯 Agent Workflow Rules

### When Adding Features
1. Update `database_schema.sql` with new tables/columns
2. Add Pydantic schemas in `src/schemas/`
3. Add repository methods in `src/repositories/`
4. Add service logic in `src/services/`
5. Add API endpoints in `src/api/v1/`
6. Write tests in `tests/unit/` or `tests/integration/`
7. Update OpenAPI spec in `api_docs/openapi.yaml`

### When Modifying Database
1. **Always** use snake_case for column names
2. **Never** hard delete (use status + deleted_at)
3. **Always** index foreign keys (Postgres doesn't auto-index)
4. **Wrap** RLS helper functions in `SELECT exists(...)`
5. **Set** `app.current_user_id` context before queries

### Common Pitfalls
- ❌ **Using SQLAlchemy ORM** - Use Supabase Python SDK directly
- ❌ **camelCase columns** - Database uses snake_case only
- ❌ **Hard deletes** - Always soft delete with status flag
- ❌ **Forgetting RLS context** - Set `app.current_user_id` before every query
- ❌ **Missing indexes** - Postgres doesn't auto-index FKs
- ❌ **Hardcoding secrets** - Store in `.env`, never commit

---

## 🔐 Security Checkpoints

Before merging any changes:
- [ ] RLS policies cover all tenant-scoped queries
- [ ] Phone numbers hidden from non-owners
- [ ] Hidden orders show only placeholder to non-owners
- [ ] User can create max 5 marketplaces
- [ ] Soft deletes enabled on all deletable entities
- [ ] Audit logging captures important actions
- [ ] Passwords hashed with Bcrypt (12 rounds)
- [ ] JWT tokens issued for authentication
- [ ] Rate limiting applied to sensitive endpoints