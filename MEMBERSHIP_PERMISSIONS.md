# Membership & Permissions Module

## Overview
This module implements a comprehensive Role-Based Access Control (RBAC) system for the Quantum Marketplace.

## Roles & Permissions

### Owner Permissions
- Create marketplace
- Edit marketplace details
- Delete marketplace (soft delete)
- Create product posts
- Create timed sales windows
- View ALL orders (including hidden ones)
- Ban/unban buyers
- Contact buyers via phone
- See order summaries

### Buyer Permissions
- Join marketplace
- View marketplace content (except hidden orders from other buyers)
- Place orders
- Choose order visibility (public/hidden)
- Leave marketplace
- View public summaries (own orders visible, others show "has placed an order")

## Directory Structure
```
src/
├── models/
│   └── permission.py          # Permission constants
├── repositories/
│   ├── membership_repository.py    # Database operations for memberships
│   └── marketplace_repository.py   # Updated with marketplace_exists
├── services/
│   └── permission_service.py     # Business logic for permissions
├── middleware/
│   └── permissions.py            # Permission verification decorators
└── schemas/
    └── membership.py             # Pydantic models for membership operations
```

## Helper Functions

### MembershipRepository
- `check_marketplace_member(db, marketplace_id, user_id)` - Check if user is a member
- `get_user_role(db, marketplace_id, user_id)` - Get user's role
- `get_user_status(db, marketplace_id, user_id)` - Get membership status
- `is_owner(db, marketplace_id, user_id)` - Check if user is owner
- `is_buyer(db, marketplace_id, user_id)` - Check if user is buyer
- `can_view_marketplace(db, marketplace_id, user_id)` - Check if user can view marketplace
- `get_owners_of_marketplace(db, marketplace_id)` - Get all owners
- `get_buyers_of_marketplace(db, marketplace_id)` - Get all buyers
- `update_role(db, marketplace_id, user_id, new_role)` - Update user's role
- `demote_owner(db, marketplace_id, user_id)` - Demote owner to buyer
- `get_member_count(db, marketplace_id, status)` - Get member count

### PermissionService
- `can_user_perform_action(db, user_id, marketplace_id, action)` - Check if action is allowed
- `get_owner_permissions(db, marketplace_id)` - Get owner permissions
- `get_buyer_permissions(db, marketplace_id, user_id)` - Get buyer permissions
- `get_all_permissions_summary(db, user_id)` - Get all user's permissions

## API Endpoints

### GET /marketplaces/{id}/permissions
Check if current user can perform an action.

**Request Body:**
```json
{
  "marketplace_id": 123,
  "action": "ban_user"
}
```

**Response:**
```json
{
  "allowed": true,
  "role": "owner",
  "permissions": {
    "can_ban_users": true,
    "can_view_all_orders": true,
    ...
  }
}
```

### PATCH /marketplaces/{id}/members/{user_id}/role
Update a member's role (owners only).

**Request Body:**
```json
{
  "new_role": "owner"
}
```

### GET /marketplaces/{id}/members/owners
Get all owners of a marketplace.

**Response:**
```json
[
  {
    "user_id": 1,
    "full_name": "John Doe",
    "email": "john@example.com"
  }
]
```

## Middleware Functions

### verify_user_is_owner
Verifies the user is an owner of the marketplace.

### verify_user_is_member
Verifies the user is a member of the marketplace.

### verify_user_not_banned
Verifies the user is not banned from the marketplace.

### verify_user_has_permission
Verifies the user has the required role.

## RLS Policies
The database schema includes RLS policies in `/home/gboateng/Projects/MarketPlace/database_schema.sql`:
- `is_marketplace_member` - Check if user is an active member
- `is_order_owner` - Check if user owns an order
- `can_view_order` - Check if user can view an order
- `can_view_sale_post` - Check if user can view a sale post
- `can_view_summary` - Check if user can view a summary

## Integration with Existing Code
- Auth module: Integrated with JWT token verification
- Marketplace module: Uses existing marketplace endpoints with permission checks
- Database schema: Uses `marketplace_memberships` table with `owner` and `buyer` roles

## Usage Examples

### 1. Check Permissions Before Action
```python
from middleware.permissions import verify_user_has_permission
from services.permission_service import PermissionService

# In your endpoint
allowed = await PermissionService.can_user_perform_action(
    db, user_id, marketplace_id, "ban_user"
)
if not allowed:
    raise HTTPException(status_code=403, detail="Permission denied")
```

### 2. Update Member Role
```python
from repositories.membership_repository import MembershipRepository

MembershipRepository.update_role(
    db, marketplace_id, user_id, "owner"
)
```

### 3. Get Permissions for User
```python
from services.permission_service import PermissionService

permissions = await PermissionService.get_owner_permissions(
    db, marketplace_id
)
# Returns: {"can_ban_users": True, "can_view_all_orders": True, ...}
```

## Testing
Test RLS policies with:
1. Owner accessing all orders (should see hidden orders)
2. Buyer accessing only public orders
3. Buyer accessing own hidden orders
4. Banned user attempting to access marketplace

## Future Enhancements
-granular permissions per marketplace
-Permission inheritance from marketplace to orders
-Permission audit logging
-Permission groups/roles templates
