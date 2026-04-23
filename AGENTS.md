# Quantum Marketplace - AGENTS.md

## Current State
- **No source code exists yet** - project is in PRD/specification phase
- Root directory contains only `quantum_marketplace_prd.md` and `.opencode/` config
- Agent skill suite is configured in `.opencode/opencode.json`

## Required Setup Before Development

### 1. Environment Variables (never commit)
- `GITHUB_PERSONAL_ACCESS_TOKEN` - Required for MCP GitHub integration (see `.opencode/opencode.json:9`)

### 2. Backend Framework Selection
Per PRD Section 15, choose one:
- **FastAPI** (Python) - Recommended for simplicity
- **NestJS** (Node.js) - For TypeScript ecosystem
- **Django REST Framework** (Python) - For rapid development

### 3. Database Preparation
- **PostgreSQL** required (with Supabase optional)
- Enable Row-Level Security (RLS) per PRD requirements
- Use `bigint identity` for primary keys (not UUIDv4 to avoid fragmentation)

---

## Agent Workflow Rules

### 1. Implementation Order (PRD Section 15.11)
Always follow this sequence - **do not skip steps**:
1. Database schema (users, marketplaces, memberships, posts, orders, summaries, audit logs)
2. Auth module (register, login, password reset, phone/email verification)
3. Marketplace module (create, join, ban/unban, delete)
4. Membership & permissions module (role-based access)
5. Posts module (standard/timed, images, visibility)
6. Orders module (place, visibility, edit/cancel, statuses)
7. Scheduler (timed order auto-closure, summary generation)
8. Admin module (moderation, reporting)
9. Tests (unit, integration, RLS policies)
10. API documentation

### 2. Critical Constraints (from PRD)
- Users can create **max 5 marketplaces** (enforce in user service)
- Marketplace deletion must be **soft delete** (status + deleted_at)
- Hidden orders: buyers see placeholder, owner sees full contents
- Timed orders: auto-close at end_time + generate summary
- Phone numbers: visible only to Marketplace owners (not other buyers)
- **Never hard delete** - always preserve audit trail

### 3. Team Conventions
- Use **snake_case** for database columns (not camelCase)
- Wrap RLS policy functions in `SELECT` to avoid per-row calls
- Use `pg_advisory_lock` for distributed locking scenarios
- Index all foreign key columns (Postgres doesn't auto-index)

---

## Testing Requirements

### Minimum Test Coverage
- RLS policies (verify users can't access other marketplaces)
- Timed order closure (manual and automatic)
- Summary generation (hidden vs visible orders)
- Marketplace creation limit (5 per user)
- Ban/unban flow (access revocation)

### Test Commands (when implemented)
- `npm run test` or `pytest` - depends on framework choice
- Test RLS policies separately (set `app.current_user_id` context)

---

## Common Mistakes to Avoid

❌ **Assume source code exists** - Verify with `ls -la` before starting  
❌ **Use camelCase in database** - Use snake_case per PostgreSQL best practices  
❌ **Hard delete** - Always use soft delete with status flags  
❌ **Forget RLS** - Enable on all tenant-scoped tables  
❌ **Skip the implementation order** - Schema must precede business logic  
❌ **Allow full order visibility** - Hidden orders show only "has placed an order" to buyers  

---

## Reference Files

| File | Purpose |
|------|---------|
| `quantum_marketplace_prd.md` | Full product specification (1024 lines) |
| `.opencode/opencode.json` | Agent configuration (orchestrator, backend-dev, tester, etc.) |
| `.opencode/skills/supabase-postgres-best-practices/AGENTS.md` | PostgreSQL optimization rules |

---

## Quick Start for New Session

1. **Read** `quantum_marketplace_prd.md` (focus: Sections 5-10 for technical requirements)
2. **Configure** environment variables from `.opencode/opencode.json`
3. **Choose** backend framework (FastAPI, NestJS, or DRF)
4. **Implement** in exact order: schema → auth → marketplace → posts → orders → scheduler → admin
5. **Test** RLS policies and timed order mechanics first
