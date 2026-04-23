-- Test script to verify table creation order
-- Run this in Supabase SQL Editor

-- 1. Create users table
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

-- 2. Create marketplaces table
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

create index marketplaces_owner_idx on marketplaces (owner_id);
create index marketplaces_status_idx on marketplaces (status);
create index marketplaces_code_idx on marketplaces (unique_code);
create index marketplaces_created_idx on marketplaces (created_at);
alter table marketplaces enable row level security;
alter table marketplaces force row level security;

-- 3. Create marketplace_memberships table (THIS IS THE ONE MISSING)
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

create index memberships_marketplace_idx on marketplace_memberships (marketplace_id);
create index memberships_user_idx on marketplace_memberships (user_id);
create index memberships_status_idx on marketplace_memberships (status);
create index memberships_role_idx on marketplace_memberships (role);
alter table marketplace_memberships enable row level security;
alter table marketplace_memberships force row level security;

-- Verify table exists
select exists (
  select 1 from information_schema.tables 
  where table_name = 'marketplace_memberships'
);

-- Test helper function using marketplace_memberships
create or replace function test_membership_check(p_marketplace_id bigint, p_user_id bigint)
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

-- Run test
select test_membership_check(1, 1);
