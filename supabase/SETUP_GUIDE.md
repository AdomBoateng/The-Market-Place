# Supabase Setup Guide

## Quick Start (5 minutes)

1. Go to https://supabase.com/dashboard
2. Create a new project (or use existing)
3. Copy the project URL and API keys
4. Paste them into your `.env` file

## Running the Database Schema

Copy the SQL from `database_schema.sql` and run it in Supabase SQL Editor:

1. Open **SQL Editor** in Supabase dashboard
2. Click **New Query**
3. **Copy the entire `database_schema.sql` file** (all 622 lines)
4. Paste into SQL Editor
5. Click **Run**

### Verify Tables Were Created

After running the schema, verify tables exist:

```sql
-- Check all tables
select table_name 
from information_schema.tables 
where table_schema = 'public' 
and table_type = 'BASE TABLE'
order by table_name;

-- Verify marketplace_memberships exists
select exists (
  select 1 from information_schema.tables 
  where table_name = 'marketplace_memberships'
);
```

## Environment Variables

Add these to your `.env`:

```bash
# Supabase (required)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
SUPABASE_STORAGE_BUCKET=marketplace-images

# Optional: S3-compatible mode
SUPABASE_USE_S3_COMPATIBLE_MODE=false
SUPABASE_S3_ENDPOINT_URL=https://your-project.storage.supabase.co/storage/v1/s3
```

## Notes

- All table names use **snake_case with plural suffix** (e.g., `marketplace_memberships`)
- RLS is enabled on all tenant-scoped tables
- Helper functions use `security definer` for consistent behavior
- Foreign key indexes are explicitly created (Postgres doesn't auto-index)