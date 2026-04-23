# Quantum Marketplace - Database Query Guide

## RLS Context Setup

```sql
-- Before ANY query, set the current user context
set app.current_user_id = '123';  -- user ID
```

## User Operations

### Register User
```sql
insert into users (full_name, phone_number, email, password_hash)
values ('John Doe', '+1234567890', 'john@example.com', '$2b$12$hash...')
returning id;
```

### Update User
```sql
update users set email = 'new@example.com', updated_at = now()
where id = current_setting('app.current_user_id', true)::bigint;
```

## Marketplace Operations

### Create Marketplace (max 5 per user)
```sql
insert into marketplaces (owner_id, name, category_or_goods, terms_and_conditions, unique_code)
values (
  current_setting('app.current_user_id', true)::bigint,
  'Fresh Food Market',
  'groceries',
  'Payment required before delivery',
  'FM2025'
)
returning id, unique_code;
```

### Soft Delete Marketplace
```sql
update marketplaces set status = 'deleted', deleted_at = now(), updated_at = now()
where id = 1;
```

### Join Marketplace
```sql
insert into marketplace_memberships (marketplace_id, user_id, role, status)
values (1, current_setting('app.current_user_id', true)::bigint, 'buyer', 'active')
on conflict (marketplace_id, user_id) do update set status = 'active', left_at = null;
```

## Membership Operations

### Ban Buyer
```sql
update marketplace_memberships
set status = 'banned', banned_at = now(), updated_at = now()
where marketplace_id = 1 and user_id = 2;
```

### Unban Buyer
```sql
update marketplace_memberships
set status = 'active', banned_at = null, updated_at = now()
where marketplace_id = 1 and user_id = 2;
```

### Leave Marketplace
```sql
update marketplace_memberships
set status = 'left', left_at = now(), updated_at = now()
where marketplace_id = 1 and user_id = current_setting('app.current_user_id', true)::bigint;
```

## Sale Post Operations

### Create Standard Post
```sql
insert into sale_posts (marketplace_id, owner_id, title, description, image_urls, payment_method, payment_timing)
values (
  1,
  current_setting('app.current_user_id', true)::bigint,
  'Fresh Beans',
  'Organic beans from local farm',
  array['https://example.com/bean1.jpg'],
  'cash',
  'before'
)
returning id;
```

### Create Timed Post
```sql
insert into sale_posts (marketplace_id, owner_id, title, description, start_time, end_time)
values (
  1,
  current_setting('app.current_user_id', true)::bigint,
  'Morning Order Window',
  'Order between 6-7 AM',
  now() + interval '1 hour',
  now() + interval '2 hours'
)
returning id;
```

### Close Sale Post (Manual)
```sql
update sale_posts set status = 'closed', updated_at = now()
where id = 1 and owner_id = current_setting('app.current_user_id', true)::bigint;
```

### Close Sale Post (Auto - by scheduler)
```sql
update sale_posts set status = 'closed', updated_at = now()
where id = 1 and end_time <= now() and status = 'active';
```

## Order Operations

### Place Order
```sql
insert into orders (marketplace_id, post_id, buyer_id, order_text, visibility)
values (
  1,
  1,
  current_setting('app.current_user_id', true)::bigint,
  '3kg beans, 2kg plantain',
  'public'  -- or 'hidden'
)
returning id;
```

### Edit Order (while open)
```sql
update orders
set order_text = '4kg beans, 2kg plantain', updated_at = now()
where id = 1 and buyer_id = current_setting('app.current_user_id', true)::bigint;
```

### Cancel Order
```sql
update orders set status = 'cancelled', updated_at = now()
where id = 1 and buyer_id = current_setting('app.current_user_id', true)::bigint;
```

## Summary Generation

### Get Order Summary (Owner View - All Orders)
```sql
select o.id, u.full_name, o.order_text, o.visibility
from orders o
join users u on u.id = o.buyer_id
join sale_posts sp on sp.id = o.post_id
where o.post_id = 1 and sp.owner_id = current_setting('app.current_user_id', true)::bigint
order by o.created_at;
```

### Get Order Summary (Public View - Only Visible Orders)
```sql
select o.id, u.full_name, o.order_text
from orders o
join users u on u.id = o.buyer_id
where o.post_id = 1 and o.visibility = 'public';
```

### Generate Summary Post
```sql
insert into summary_posts (marketplace_id, source_post_id, summary_content_public, summary_content_owner, closure_type)
values (
  1,
  1,
  '{"buyers": [{"name": "Alice", "order": "3kg beans"}, {"name": "Bob", "order": "2kg beans"}]}',
  '{"buyers": [{"name": "Alice", "order": "3kg beans"}, {"name": "Bob", "order": "2kg beans"}, {"name": "Hidden Buyer", "order": "hidden"}]}',
  'automatic'
)
returning id;
```

## Admin Operations

### Suspend User
```sql
update users set status = 'suspended', updated_at = now()
where id = 1;
```

### Suspend Marketplace
```sql
update marketplaces set status = 'suspended', updated_at = now()
where id = 1;
```

### View Audit Logs
```sql
select * from audit_logs
order by created_at desc
limit 50;
```

## Common Query Patterns

### Get All Marketplaces for User
```sql
set app.current_user_id = '123';

select m.*
from marketplaces m
left join marketplace_memberships mm on mm.marketplace_id = m.id
where m.status = 'active'
  and (m.owner_id = current_setting('app.current_user_id', true)::bigint
       or mm.user_id = current_setting('app.current_user_id', true)::bigint)
  and (mm.status is null or mm.status = 'active');
```

### Get Orders for Post with Visibility
```sql
set app.current_user_id = '123';

-- Check if user is owner
select sp.owner_id into v_owner_id from sale_posts sp where sp.id = 1;

-- If owner, see all orders
select o.*, u.full_name
from orders o
join users u on u.id = o.buyer_id
where o.post_id = 1;

-- If buyer, see only public + own
select o.*, u.full_name
from orders o
join users u on u.id = o.buyer_id
where o.post_id = 1 and (o.visibility = 'public' or o.buyer_id = current_setting('app.current_user_id', true)::bigint);
```

### Count Active Marketplaces for User (Limit Check)
```sql
select count(*) as marketplace_count
from marketplaces
where owner_id = current_setting('app.current_user_id', true)::bigint
  and status = 'active';
```

### Get Marketplace Members (for Contact - Phone Numbers)
```sql
set app.current_user_id = '123';

-- Verify user is owner first
select owner_id into v_owner from marketplaces where id = 1;

if v_owner = current_setting('app.current_user_id', true)::bigint then
  -- Owner can see phone numbers
  select u.full_name, u.phone_number, mm.role
  from marketplace_memberships mm
  join users u on u.id = mm.user_id
  where mm.marketplace_id = 1 and mm.status = 'active';
else
  -- Buyers cannot see phone numbers (RLS enforces this)
  select u.full_name
  from marketplace_memberships mm
  join users u on u.id = mm.user_id
  where mm.marketplace_id = 1 and mm.status = 'active';
end if;
```

## Performance Tips

### RLS Function Optimization
RLS functions should always use `SELECT exists(...)` pattern to avoid per-row calls:

```sql
-- GOOD: Called once, cached
create function is_member(p_id bigint) returns boolean as $$
  select exists (select 1 from memberships where marketplace_id = p_id and user_id = current_user_id());
$$;

-- BAD: Called for every row
create function is_member_bad(p_id bigint) returns boolean as $$
  select count(*) > 0 from memberships where marketplace_id = p_id and user_id = current_user_id();
$$;
```

### Indexing Tips
- All FK columns are indexed (see `database_schema.sql`)
- Add partial indexes for frequently filtered subsets:
```sql
create index orders_pending_idx on orders (created_at) where status = 'pending';
create index users_active_idx on users (email) where status = 'active';
```
