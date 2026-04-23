# Quantum Marketplace Database Schema

## Overview

This PostgreSQL schema implements the Quantum Marketplace database with Row-Level Security (RLS) for multi-tenant isolation.

**Version:** 2.0.0  
**Database:** Supabase PostgreSQL (managed) with RLS  
**Schema File:** `database_schema.sql`

## Supabase Setup

### Option 1: Supabase Dashboard (Easiest)

1. Go to [Supabase Dashboard](https://supabase.com/dashboard)
2. Navigate to **SQL Editor**
3. Copy entire content of `database_schema.sql`
4. Paste and click **Run**

### Option 2: Supabase CLI

```bash
# Link your project
supabase link --project-ref <your-project-ref>

# Push schema (runs database_schema.sql)
supabase db push

# Check migration status
supabase migration list
```

### Option 3: psql Command Line

```bash
DATABASE_URL="postgresql://postgres:<password>@db.<project-ref>.supabase.co:5432/postgres"
psql "$DATABASE_URL" -f database_schema.sql
```

## Architecture

### Core Tables

| Table | Description | RLS Enabled |
|-------|-------------|-------------|
| `users` | User accounts with authentication | ✅ |
| `marketplaces` | Marketplace entities (soft delete) | ✅ |
| `marketplace_memberships` | User membership with roles | ✅ |
| `sale_posts` | Product/timed order posts | ✅ |
| `orders` | Buyer orders with visibility | ✅ |
| `summary_posts` | Generated order summaries | ✅ |
| `admins` | Web app administrators | ✅ |
| `audit_logs` | Change tracking | ✅ |

### Key Technical Decisions

1. **Primary Keys**: `bigint generated always as identity` (not UUIDv4 to avoid index fragmentation)
2. **Column Naming**: All snake_case (PostgreSQL best practice)
3. **Soft Deletes**: `deleted_at` timestamp + `status` column (never hard delete)
4. **Status Columns**: Enum-style with CHECK constraints
5. **RLS**: Database-enforced multi-tenant isolation with `FORCE ROW LEVEL SECURITY`
6. **Performance**: All foreign keys indexed (Postgres doesn't auto-index)
7. **Optimization**: RLS helper functions wrapped in `SELECT EXISTS` to avoid per-row calls

## Data Model Relationships

```
users (id)
  └─ marketplaces (owner_id)
    └─ marketplace_memberships (marketplace_id, user_id)
      └─ sale_posts (marketplace_id, owner_id)
        └─ orders (post_id, buyer_id, marketplace_id)
      └─ summary_posts (marketplace_id, source_post_id)
  └─ admins (id)
  └─ audit_logs (actor_id)
```

## Row-Level Security (RLS)

All tables have RLS enabled with `FORCE ROW LEVEL SECURITY`. This ensures all queries are automatically filtered.

### RLS Session Context

Before running queries, set the current user context:

```sql
-- Set current user (application must provide this)
set app.current_user_id = '123';

-- Optional: set role for admin/user distinction
set app.current_role = 'user';  -- or 'admin'
```

### Policy Pattern

```sql
-- Helper function wrapped in SELECT EXISTS (avoid per-row calls)
create or replace function can_view_sales(p_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from sales s
    where s.id = p_id
      and s.user_id = p_user_id
  );
$$;

-- Policy uses helper function
create policy sales_access on sales
  for all
  using (can_view_sales(id, get_current_user_id()));
```

Supabase provides `auth.uid()` for automatic user detection. For custom auth, use `set_config()`:

```sql
-- Supabase Auth (automatic)
set config.jwt.claims.role = 'user';

-- Custom Auth (manual)
set_config('app.current_user_id', '123', true);
set_config('app.current_role', 'user', true);
```

## Key Constraints

### 1. Marketplace Creation Limit
```sql
-- Users can create max 5 active marketplaces
trigger: check_marketplace_limit_trigger
```

### 2. Soft Delete
```sql
-- marketplace.status = 'deleted' → deleted_at timestamp
-- Data preserved for audit trail
trigger: before_marketplace_update
```

### 3. Hidden Orders
```sql
-- orders.visibility: 'public' or 'hidden'
-- Public: all buyers see buyer name + order
-- Hidden: only owner sees full contents
```

### 4. Phone Number Visibility
```sql
-- Only marketplace owners see buyer phone numbers
-- Enforced via RLS in marketplace_memberships queries
```

### 5. Timed Orders
```sql
-- sale_posts.end_time triggers auto-close
-- summary_posts generated at closure
```

## RLS Policies Summary

| Table | Policy | Condition |
|-------|--------|-----------|
| `users` | Self-access | `id = current_user_id` |
| `marketplaces` | Owner access | `owner_id = current_user_id` |
| `marketplace_memberships` | Active members only | `is_marketplace_member()` |
| `sale_posts` | Marketplace members can view | `can_view_sale_post()` |
| `orders` | Owner/buyer access | `is_order_owner()` |
| `summary_posts` | Marketplace members | `can_view_summary()` |
| `admins` | Admin-only | `is_admin_user()` |
| `audit_logs` | Admin-only | `is_admin_user()` |

## Performance Indexes

All foreign keys are indexed (PostgreSQL doesn't auto-index):

```sql
-- Example: marketplaces -> users
create index marketplaces_owner_idx on marketplaces (owner_id);

-- Composite indexes for common query patterns
create index sale_posts_time_idx on sale_posts (end_time) 
  where end_time is not null and status = 'active';

-- Partial indexes for active records
create index users_active_idx on users (id) where status = 'active';
```

## Usage

### Setting User Context (for RLS)

```sql
-- Before queries, set the current user
set app.current_user_id = '123';

-- Now queries automatically filter by RLS policies
select * from orders;  -- Returns only orders for user 123
```

### Soft Delete (Marketplace)

```sql
-- Instead of DELETE, update status
update marketplaces set status = 'deleted' where id = 1;

-- Or use the trigger (DELETE fires trigger)
delete from marketplaces where id = 1;  -- Sets deleted_at automatically
```

### Query Examples

#### Get Active Marketplaces for User

```sql
-- With RLS context set
set app.current_user_id = '123';

-- Get all active marketplaces where user is owner or member
select distinct m.*
from marketplaces m
left join marketplace_memberships mm on mm.marketplace_id = m.id
where m.status = 'active'
  and (m.owner_id = current_setting('app.current_user_id', true)::bigint
       or mm.user_id = current_setting('app.current_user_id', true)::bigint)
  and (mm.status is null or mm.status = 'active');
```

#### Get Orders with Visibility Control

```sql
-- Buyer sees only public orders + own orders
-- Owner sees all orders
select *
from orders
where (visibility = 'public' or buyer_id = current_setting('app.current_user_id', true)::bigint);
```

## Migration Strategy

### Phase 1: Core Schema
```bash
# Use Supabase Dashboard SQL Editor or psql
psql <supabase_connection_string> -f database_schema.sql
```

### Phase 2: RLS Testing
```bash
# Set Supabase user context in application
# RLS automatically filters based on current user
```

### Phase 3: Constraints Validation
```sql
-- Test marketplace limit (max 5)
-- Test soft delete (deleted_at set)
-- Test RLS policies (proper filtering)
```

## Troubleshooting

### RLS Not Working

```sql
-- Verify RLS is enabled
select tablename, relrowsecurity, relforcerowsecurity
from pg_tables
join pg_class on pg_class.relname = pg_tables.tablename
where schemaname = 'public';

-- Enable if missing
alter table orders enable row level security;
alter table orders force row level security;
```

### Missing Foreign Key Index

```sql
-- Find missing FK indexes
select
  conrelid::regclass as table_name,
  a.attname as fk_column
from pg_constraint c
join pg_attribute a on a.attrelid = c.conrelid and a.attnum = any(c.conkey)
where c.contype = 'f'
  and not exists (
    select 1 from pg_index i
    where i.indrelid = c.conrelid and a.attnum = any(i.indkey)
  );
```

### Connection Issues

```sql
-- Verify Supabase connection
select version();

-- Check RLS policies
select schemaname, tablename, policyname
from pg_policies
where schemaname = 'public';
```

## Best Practices

1. **Always set user context** before queries: `set app.current_user_id = 'X'`
2. **Never hard delete**: use soft delete with `status` or `deleted_at`
3. **Index all FKs**: PostgreSQL doesn't auto-index foreign keys
4. **Wrap RLS functions in SELECT**: Avoids per-row function calls
5. **Test RLS policies**: Verify isolation between test users
6. **Use FORCES ROW LEVEL SECURITY**: Ensures all queries are filtered

## Supabase-Specific Patterns

### Helper Functions

All RLS helper functions use `get_current_user_id()` to get the authenticated user:

```sql
-- Get current user ID
select get_current_user_id();

-- Check if user is marketplace member
select is_marketplace_member(123, get_current_user_id());

-- Check if user is admin
select is_admin_user(get_current_user_id());
```

### RLS Policy Naming Convention

```sql
-- Format: {table}_{action}_{condition}
create policy users_self_access on users ...
create policy marketplace_members_read on marketplace_memberships ...
create policy sale_posts_owner_access on sale_posts ...
```

### Supabase Auth Integration

When using Supabase Auth, set the user context in your application:

```python
# Python example with Supabase client
from supabase import create_client

supabase = create_client(url, key)

# User is authenticated by Supabase
user_id = supabase.auth.get_user().user.id

# Set session variable for RLS
supabase.rpc('set_config', {'setting': 'app.current_user_id', 'value': str(user_id)})
```

## Future Enhancements

- [ ] Partition `audit_logs` by time (monthly)
- [ ] Add GIN index on `metadata_json` for audit queries
- [ ] Implement advisory locks for order closure atomicity
- [ ] Add partial indexes for active users/marketplaces
- [ ] Time-series partitioning for audit logs (100M+ rows)

## References

- [Supabase RLS Documentation](https://supabase.com/docs/guides/auth/row-level-security)
- [Supabase SQL Editor](https://supabase.com/docs/guides/database/sql-editor)
- [Supabase CLI](https://supabase.com/docs/guides/local-development/cli)
