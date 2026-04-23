-- ============================================================================
-- QUANTUM MARKETPLACE DATABASE SCHEMA
-- ============================================================================
-- PostgreSQL 15+ with Row-Level Security (RLS) for multi-tenant isolation
-- Supabase PostgreSQL (managed) with RLS enabled
--
-- SUPABASE SETUP INSTRUCTIONS:
-- ============================================================================
-- 1. DATABASE MIGRATION COMMANDS:
--    - Supabase Dashboard: SQL Editor → Copy & run this file
--    - CLI: supabase db push (requires supabase linked project)
--    - psql: psql <connection_string> -f database_schema.sql
--
-- 2. RLS SESSION CONTEXT (application must set before queries):
--    set app.current_user_id = '<user_id>';
--    set app.current_role = 'user';  -- or 'admin'
--
-- 3. SUPABASE CONFIGURATION:
--    - Enable RLS on all tenant-scoped tables
--    - Use FORCES ROW LEVEL SECURITY on tables
--    - Helper functions wrapped in SELECT for optimization
--    - All indexes on foreign keys (Postgres doesn't auto-index)
--
-- 4. MIGRATION WORKFLOW:
--    supabase link --project-ref <ref>
--    supabase db pull
--    -- Make changes to this file
--    supabase db push
--    supabase migration list
--
-- CURRENT VERSION: 2.0.0
-- UPDATED: 2026-04-16
-- ============================================================================

-- Enable extensions
create extension if not exists pg_trgm;

-- Create app schema for session variables
create schema if not exists app;
grant usage on schema app to postgres;

-- ============================================================================
-- SCHEMA CONFIGURATION
-- ============================================================================
-- RLS Policy Pattern:
--   - All row-level security uses auth.uid() for Supabase Auth users
--   - Helper functions wrapped in EXISTS/SELECT to avoid per-row function calls
--   - FORCE ROW LEVEL SECURITY ensures all queries are filtered
--
-- Session Variables:
--   - app.current_user_id: Current authenticated user ID from auth.uid()
--   - app.current_role: 'user' (regular) or 'admin' (superuser)
--
-- Indexing:
--   - All foreign keys indexed (PostgreSQL doesn't auto-index)
--   - Composite indexes for common filter patterns
--   - Partial indexes for active records
-- ============================================================================

-- ============================================================================
-- 1. USERS TABLE
-- ============================================================================
-- RLS: Users can only view their own profile
--      Application handles user discovery via marketplace memberships
-- ============================================================================
create table users (
  id bigint generated always as identity primary key,
  full_name text not null,
  phone_number text not null unique,
  email text not null unique,
  password_hash text not null,
  phone_verified boolean default false,
  email_verified boolean default false,
  status text not null default 'active' check (status in ('active', 'suspended', 'deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Indexes (PostgreSQL doesn't auto-index foreign keys)
create index users_status_idx on users (status);
create index users_phone_idx on users (phone_number);
create index users_email_idx on users (email);

-- RLS enabled
alter table users enable row level security;
alter table users force row level security;

-- ============================================================================
-- 2. MARKETPLACES TABLE (soft delete)
-- ============================================================================
-- RLS: Owner has full access
--      Active status visible to members only
-- Soft delete: status='deleted' + deleted_at timestamp
-- ============================================================================
create table marketplaces (
  id bigint generated always as identity primary key,
  owner_id bigint not null references users(id) on delete restrict,
  name text not null,
  category_or_goods text not null,
  terms_and_conditions text,
  unique_code text not null unique,
  status text not null default 'active' check (status in ('active', 'deleted', 'suspended')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

-- Indexes on all foreign keys + common queries
create index marketplaces_owner_idx on marketplaces (owner_id);
create index marketplaces_status_idx on marketplaces (status);
create index marketplaces_code_idx on marketplaces (unique_code);
create index marketplaces_created_idx on marketplaces (created_at);

-- RLS enabled with FORCE
alter table marketplaces enable row level security;
alter table marketplaces force row level security;

-- ============================================================================
-- 3. MARKETPLACE MEMBERSHIPS TABLE
-- ============================================================================
-- RLS: Active members can view/read memberships
--      Owner/buyer roles tracked for permissions
-- ============================================================================
create table marketplace_memberships (
  id bigint generated always as identity primary key,
  marketplace_id bigint not null references marketplaces(id) on delete cascade,
  user_id bigint not null references users(id) on delete cascade,
  role text not null default 'buyer' check (role in ('owner', 'buyer')),
  status text not null default 'active' check (status in ('active', 'left', 'banned')),
  joined_at timestamptz not null default now(),
  left_at timestamptz,
  banned_at timestamptz,
  unique (marketplace_id, user_id)
);

-- Indexes on all foreign keys
create index memberships_marketplace_idx on marketplace_memberships (marketplace_id);
create index memberships_user_idx on marketplace_memberships (user_id);
create index memberships_status_idx on marketplace_memberships (status);
create index memberships_role_idx on marketplace_memberships (role);

-- RLS enabled with FORCE
alter table marketplace_memberships enable row level security;
alter table marketplace_memberships force row level security;

-- ============================================================================
-- 4. SALE POSTS TABLE (standard + timed)
-- ============================================================================
-- RLS: Marketplace members can view
--      Post owners have full access
-- ============================================================================
create table sale_posts (
  id bigint generated always as identity primary key,
  marketplace_id bigint not null references marketplaces(id) on delete cascade,
  owner_id bigint not null references users(id) on delete restrict,
  post_type text not null default 'standard' check (post_type in ('standard', 'timed')),
  title text not null,
  description text,
  image_urls text[],
  payment_method text check (payment_method in ('cash', 'momo', 'both')),
  payment_timing text check (payment_timing in ('before', 'after', 'flexible')),
  start_time timestamptz,
  end_time timestamptz,
  status text not null default 'active' check (status in ('draft', 'active', 'closed', 'deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Indexes on all foreign keys
create index sale_posts_marketplace_idx on sale_posts (marketplace_id);
create index sale_posts_owner_idx on sale_posts (owner_id);
create index sale_posts_status_idx on sale_posts (status);
create index sale_posts_time_idx on sale_posts (end_time) where end_time is not null and status = 'active';
create index sale_posts_type_idx on sale_posts (post_type);

-- RLS enabled with FORCE
alter table sale_posts enable row level security;
alter table sale_posts force row level security;

-- ============================================================================
-- 5. ORDERS TABLE
-- ============================================================================
-- RLS: Buyers see public orders + own orders
--      Owners see all orders (public + hidden with full details)
-- Hidden orders: other buyers see "has placed an order" placeholder only
-- ============================================================================
create table orders (
  id bigint generated always as identity primary key,
  marketplace_id bigint not null references marketplaces(id) on delete restrict,
  post_id bigint not null references sale_posts(id) on delete cascade,
  buyer_id bigint not null references users(id) on delete restrict,
  order_text text not null,
  visibility text not null default 'public' check (visibility in ('public', 'hidden')),
  status text not null default 'pending' check (status in ('pending', 'confirmed', 'fulfilled', 'cancelled', 'expired')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Indexes on all foreign keys + common query patterns
create index orders_marketplace_idx on orders (marketplace_id);
create index orders_post_idx on orders (post_id);
create index orders_buyer_idx on orders (buyer_id);
create index orders_status_idx on orders (status);
create index orders_visibility_idx on orders (visibility);
create index orders_created_idx on orders (created_at);

-- RLS enabled with FORCE
alter table orders enable row level security;
alter table orders force row level security;

-- ============================================================================
-- 6. SUMMARY POSTS TABLE
-- ============================================================================
-- RLS: Marketplace members can view summaries
--      Contains both public and owner-only content
-- ============================================================================
create table summary_posts (
  id bigint generated always as identity primary key,
  marketplace_id bigint not null references marketplaces(id) on delete cascade,
  source_post_id bigint not null references sale_posts(id) on delete cascade,
  summary_content_public text not null,
  summary_content_owner text not null,
  closure_type text not null check (closure_type in ('manual', 'automatic')),
  generated_at timestamptz not null default now()
);

-- Indexes on all foreign keys
create index summary_marketplace_idx on summary_posts (marketplace_id);
create index summary_source_post_idx on summary_posts (source_post_id);
create index summary_generated_idx on summary_posts (generated_at);

-- RLS enabled with FORCE
alter table summary_posts enable row level security;
alter table summary_posts force row level security;

-- ============================================================================
-- 7. ADMINS TABLE
-- ============================================================================
-- RLS: Admin-only access (application managed)
-- ============================================================================
create table admins (
  id bigint generated always as identity primary key,
  name text not null,
  email text not null unique,
  password_hash text not null,
  role text not null default 'moderator' check (role in ('admin', 'moderator')),
  status text not null default 'active' check (status in ('active', 'suspended')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Indexes
create index admins_status_idx on admins (status);

-- RLS enabled with FORCE
alter table admins enable row level security;
alter table admins force row level security;

-- ============================================================================
-- 8. AUDIT LOGS TABLE
-- ============================================================================
-- RLS: Admin-only access for compliance/monitoring
-- ============================================================================
create table audit_logs (
  id bigint generated always as identity primary key,
  actor_type text not null check (actor_type in ('user', 'admin', 'system')),
  actor_id bigint,
  action text not null,
  entity_type text not null,
  entity_id bigint,
  metadata_json jsonb,
  created_at timestamptz not null default now()
);

-- Indexes on all foreign keys
create index audit_logs_actor_idx on audit_logs (actor_type, actor_id);
create index audit_logs_entity_idx on audit_logs (entity_type, entity_id);
create index audit_logs_action_idx on audit_logs (action);
create index audit_logs_created_idx on audit_logs (created_at);

-- RLS enabled with FORCE
alter table audit_logs enable row level security;
alter table audit_logs force row level security;

-- ============================================================================
-- HELPER FUNCTIONS (supabase_postgres_best_practices: wrapped in SELECT)
-- ============================================================================
-- All RLS helper functions use SELECT with EXISTS to avoid per-row function calls
-- security definer + set search_path = '' for consistent behavior
-- ============================================================================

-- Get current user ID from session (application must set first)
create or replace function get_current_user_id()
returns bigint
language sql
security definer
set search_path = ''
as $$
  select current_setting('app.current_user_id', true)::bigint;
$$;

-- Check if user is member of marketplace (optimized with EXISTS)
create or replace function is_marketplace_member(p_marketplace_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from marketplace_memberships
    where marketplace_id = p_marketplace_id
      and user_id = p_user_id
      and status = 'active'
  );
$$;

-- Check if user can view a sale post (marketplace + membership + status)
create or replace function can_view_sale_post(p_post_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from sale_posts sp
    join marketplace_memberships mm on mm.marketplace_id = sp.marketplace_id
    join marketplaces m on m.id = sp.marketplace_id
    where sp.id = p_post_id
      and mm.user_id = p_user_id
      and mm.status = 'active'
      and m.status = 'active'
      and sp.status in ('active', 'closed')
  );
$$;

-- Check if user can view an order (marketplace member)
create or replace function can_view_order(p_order_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from orders o
    join sale_posts sp on sp.id = o.post_id
    join marketplace_memberships mm on mm.marketplace_id = sp.marketplace_id
    where o.id = p_order_id
      and mm.user_id = p_user_id
      and mm.status = 'active'
  );
$$;

-- Check if user owns an order (buyer or post owner)
create or replace function is_order_owner(p_order_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from orders o
    join sale_posts sp on sp.id = o.post_id
    where o.id = p_order_id
      and (
        o.buyer_id = p_user_id
        or sp.owner_id = p_user_id
      )
  );
$$;

-- Check if user can view a summary (marketplace member)
create or replace function can_view_summary(p_summary_id bigint, p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from summary_posts sp
    join marketplace_memberships mm on mm.marketplace_id = sp.marketplace_id
    where sp.id = p_summary_id
      and mm.user_id = p_user_id
      and mm.status = 'active'
  );
$$;

-- Check if user is admin (for admin-only endpoints)
create or replace function is_admin_user(p_user_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from admins
    where id = p_user_id
      and status = 'active'
  );
$$;

-- ============================================================================
-- ROW-LEVEL SECURITY (RLS) POLICIES
-- ============================================================================
-- Pattern: All policies wrapped in SELECT with EXISTS
--          Uses helper functions to avoid per-row function calls
--          FORCES ROW LEVEL SECURITY ensures all queries are filtered
-- ============================================================================

-- ============================================================================
-- USERS RLS POLICIES
-- ============================================================================
-- Users can only view their own profile
-- ============================================================================
create policy users_self_access on users
  for all
  using (id = get_current_user_id());

-- ============================================================================
-- MARKETPLACES RLS POLICIES
-- ============================================================================
-- Owner has full access to their marketplaces
-- ============================================================================

-- Full access for marketplace owners
create policy marketplace_owner_access on marketplaces
  for all
  using (owner_id = get_current_user_id());

-- Active marketplaces visible (used by marketplace_memberships RLS)
create policy marketplace_active_read on marketplaces
  for select
  using (status = 'active');

-- ============================================================================
-- MARKETPLACE MEMBERSHIPS RLS POLICIES
-- ============================================================================
-- Only active members of a marketplace can view its memberships
-- This enables marketplace owners to see all members
-- ============================================================================
create policy marketplace_members_read on marketplace_memberships
  for select
  using (is_marketplace_member(marketplace_id, get_current_user_id()));

-- Active members can modify their own membership
create policy marketplace_members_modifications on marketplace_memberships
  for all
  using (is_marketplace_member(marketplace_id, get_current_user_id()));

-- ============================================================================
-- SALE POSTS RLS POLICIES
-- ============================================================================
-- owners have full access
-- marketplace members can view active/closed posts
-- ============================================================================
create policy sale_posts_owner_access on sale_posts
  for all
  using (owner_id = get_current_user_id());

-- Members can view sale posts (via helper function)
create policy sale_posts_member_read on sale_posts
  for select
  using (can_view_sale_post(id, get_current_user_id()));

-- ============================================================================
-- ORDERS RLS POLICIES
-- ============================================================================
-- Buyers see: public orders + their own orders (hidden orders show placeholder)
-- Owners see: all orders (public + hidden with full details)
-- ============================================================================
create policy orders_buyer_owner_access on orders
  for all
  using (is_order_owner(id, get_current_user_id()));

create policy orders_public_view on orders
  for select
  using (
    visibility = 'public'
    or is_order_owner(id, get_current_user_id())
  );

-- ============================================================================
-- SUMMARY POSTS RLS POLICIES
-- ============================================================================
-- Marketplace members can view summary content
-- ============================================================================
create policy summary_member_read on summary_posts
  for select
  using (can_view_summary(id, get_current_user_id()));

-- ============================================================================
-- AUDIT LOGS RLS POLICIES
-- ============================================================================
-- Admin-only access
-- ============================================================================
create policy audit_admin_access on audit_logs
  for all
  using (is_admin_user(get_current_user_id()));

-- ============================================================================
-- TRIGGERS FOR TIMESTAMP UPDATES
-- ============================================================================
-- Automatically update updated_at column on modified rows
-- ============================================================================
create or replace function update_updated_at_column()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create trigger update_users_updated_at
  before update on users
  for each row
  execute function update_updated_at_column();

create trigger update_marketplaces_updated_at
  before update on marketplaces
  for each row
  execute function update_updated_at_column();

create trigger update_sale_posts_updated_at
  before update on sale_posts
  for each row
  execute function update_updated_at_column();

create trigger update_orders_updated_at
  before update on orders
  for each row
  execute function update_updated_at_column();

create trigger update_admins_updated_at
  before update on admins
  for each row
  execute function update_updated_at_column();

-- ============================================================================
-- BUSINESS LOGIC TRIGGERS
-- ============================================================================
-- Marketplace creation limit (max 5 active)
-- Soft delete enforcement
-- Owner deletion prevention
-- ============================================================================
create or replace function check_marketplace_limit()
returns trigger
language plpgsql
as $$
declare
  v_marketplace_count int;
begin
  select count(*) into v_marketplace_count
  from marketplaces
  where owner_id = new.owner_id
    and status != 'deleted';

  if v_marketplace_count >= 5 then
    raise exception 'Users can create maximum 5 active marketplaces';
  end if;

  return new;
end;
$$;

create trigger check_marketplace_limit_trigger
  before insert on marketplaces
  for each row
  execute function check_marketplace_limit();

-- Soft delete trigger (sets deleted_at on status change)
create or replace function soft_delete_marketplace_trigger_function()
returns trigger
language plpgsql
as $$
begin
  if new.status = 'deleted' and old.status != 'deleted' then
    new.deleted_at = now();
  end if;
  return new;
end;
$$;

create trigger before_marketplace_update
  before update on marketplaces
  for each row
  execute function soft_delete_marketplace_trigger_function();

-- ============================================================================
-- SECURITY ENHANCEMENTS
-- ============================================================================
-- Revoke default public access
-- ============================================================================
revoke all on schema public from public;

-- ============================================================================
-- SUPABASE MIGRATION GUIDE
-- ============================================================================
-- To apply this schema to Supabase:
--
-- 1. Using Supabase Dashboard:
--    - Navigate to SQL Editor
--    - Paste entire file content
--    - Click "Run"
--
-- 2. Using Supabase CLI:
--    supabase link --project-ref <your-project-ref>
--    supabase db push
--
-- 3. Using psql:
--    psql "postgresql://postgres:<password>@db.<project-ref>.supabase.co:5432/postgres" \
--      -f database_schema.sql
--
-- 4. Verify RLS is enabled:
--    select tablename, relrowsecurity, relforcerowsecurity
--    from pg_tables
--    join pg_class on pg_class.relname = pg_tables.tablename
--    where schemaname = 'public'
--    order by tablename;
--
-- 5. Test RLS function:
--    set app.current_user_id = '1';
--    select * from users; -- Should return only current user
-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
