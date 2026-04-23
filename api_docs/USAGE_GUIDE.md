# Quantum Marketplace - API Usage Guide

This guide covers key workflows and common use cases for the Quantum Marketplace API.

## Table of Contents

1. [Authentication](#authentication)
2. [User Workflows](#user-workflows)
3. [Marketplace Workflows](#marketplace-workflows)
4. [Order Workflows](#order-workflows)
5. [Admin Workflows](#admin-workflows)
6. [Error Handling](#error-handling)

---

## Authentication

### Register New User

```http
POST /auth/register
Content-Type: application/json

{
  "full_name": "John Doe",
  "phone_number": "+1234567890",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Registration successful. Please verify your email and phone number.",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "identifier": "john@example.com",
  "password": "SecurePass123!"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone_verified": false,
    "email_verified": false
  }
}
```

### Token Refresh

```http
POST /auth/refresh
Authorization: Bearer <refresh_token>
```

**Response**: `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer"
}
```

---

## User Workflows

### Get User Profile

```http
GET /me
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "full_name": "John Doe",
  "phone_number": "+1234567890",
  "email": "john@example.com",
  "phone_verified": true,
  "email_verified": true,
  "status": "active",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Update Profile

```http
PATCH /me
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "full_name": "John Doe Updated",
  "email": "john.doe@example.com"
}
```

### List User Marketplaces

```http
GET /me/marketplaces?role=owner&status=active&page=1&page_size=20
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "id": "110e8400-e29b-41d4-a716-446655440000",
      "unique_code": "FMK-2024",
      "name": "Fresh Produce Market",
      "category_or_goods": "Fresh fruits and vegetables",
      "status": "active",
      "member_count": 25,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "current_page": 1,
    "page_size": 20,
    "total_items": 1,
    "total_pages": 1
  }
}
```

---

## Marketplace Workflows

### Create Marketplace

```http
POST /marketplaces
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "name": "Fresh Produce Market",
  "category_or_goods": "Fresh fruits and vegetables",
  "terms_and_conditions": "All produce is organic and locally sourced. Payment is cash only."
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Marketplace created successfully",
  "marketplace": {
    "id": "110e8400-e29b-41d4-a716-446655440000",
    "unique_code": "FMK-2024",
    "name": "Fresh Produce Market",
    "category_or_goods": "Fresh fruits and vegetables",
    "terms_and_conditions": "All produce is organic and locally sourced. Payment is cash only.",
    "status": "active",
    "created_at": "2024-03-15T10:30:00Z"
  }
}
```

### Join Marketplace

```http
POST /marketplaces/join
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "unique_code": "FMK-2024"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Successfully joined marketplace",
  "membership": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "marketplace_id": "110e8400-e29b-41d4-a716-446655440000",
    "marketplace_name": "Fresh Produce Market",
    "role": "buyer",
    "status": "active",
    "joined_at": "2024-03-15T14:30:00Z"
  }
}
```

### List Members

```http
GET /marketplaces/{marketplace_id}/members?role=all&status=active&page=1&page_size=50
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "user_id": "220e8400-e29b-41d4-a716-446655440000",
      "full_name": "Jane Smith",
      "phone_number": "+19876543210",
      "email": "jane@example.com",
      "role": "buyer",
      "status": "active",
      "joined_at": "2024-02-15T10:30:00Z"
    }
  ],
  "pagination": {
    "current_page": 1,
    "page_size": 50,
    "total_items": 25,
    "total_pages": 1
  }
}
```

---

## Order Workflows

### Create Timed Order Post

```http
POST /marketplaces/{marketplace_id}/posts
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "post_type": "timed",
  "title": "Fresh Organic Tomatoes",
  "description": "Fresh organic tomatoes, grown locally without pesticides.",
  "payment_method": "cash",
  "payment_timing": "before",
  "start_time": "2024-03-20T06:00:00Z",
  "end_time": "2024-03-20T08:00:00Z"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Post created successfully",
  "post": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "post_type": "timed",
    "title": "Fresh Organic Tomatoes",
    "start_time": "2024-03-20T06:00:00Z",
    "end_time": "2024-03-20T08:00:00Z",
    "status": "active",
    "created_at": "2024-03-15T10:30:00Z"
  }
}
```

### Place Order (Hidden)

```http
POST /posts/{post_id}/orders
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "order_text": "2kg tomatoes, 1kg onions, 5 peppers",
  "visibility": "hidden"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Order placed successfully",
  "order_id": "770e8400-e29b-41d4-a716-446655440000",
  "visibility": "hidden",
  "order_text": "2kg tomatoes, 1kg onions, 5 peppers",
  "status": "pending",
  "created_at": "2024-03-15T14:30:00Z"
}
```

### Place Order (Visible)

```http
POST /posts/{post_id}/orders
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "order_text": "2kg tomatoes, 1kg onions, 5 peppers",
  "visibility": "public"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Order placed successfully",
  "order_id": "770e8400-e29b-41d4-a716-446655440000",
  "visibility": "public",
  "order_text": "2kg tomatoes, 1kg onions, 5 peppers",
  "status": "pending",
  "created_at": "2024-03-15T14:30:00Z"
}
```

### Get Order Summary

```http
GET /posts/{post_id}/summary
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "post_id": "550e8400-e29b-41d4-a716-446655440000",
  "post_title": "Fresh Organic Tomatoes",
  "post_type": "timed",
  "closure_type": "automatic",
  "closed_at": "2024-03-20T08:00:00Z",
  "summary": {
    "buyer_count": 15,
    "visible_order_count": 10,
    "hidden_order_count": 5,
    "total_orders": 15,
    "visible_orders": [
      {
        "buyer_name": "Alice Johnson",
        "order_text": "2kg tomatoes, 1kg onions",
        "order_visibility": "public",
        "placed_at": "2024-03-20T07:30:00Z"
      }
    ],
    "hidden_order_placeholders": [
      {
        "buyer_name": "Bob Williams",
        "order_text": "[Hidden order]",
        "order_visibility": "hidden",
        "placed_at": "2024-03-20T07:45:00Z"
      }
    ]
  }
}
```

### Get Owner View (All Orders)

```http
GET /posts/{post_id}/orders/owner-view
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440000",
      "marketplace_name": "Fresh Produce Market",
      "post_title": "Fresh Organic Tomatoes",
      "buyer_id": "220e8400-e29b-41d4-a716-446655440000",
      "buyer_name": "Jane Smith",
      "buyer_phone": "+19876543210",
      "order_text": "2kg tomatoes, 1kg onions, 5 peppers",
      "visibility": "hidden",
      "status": "pending",
      "created_at": "2024-03-15T14:30:00Z"
    }
  ],
  "pagination": {
    "current_page": 1,
    "page_size": 100,
    "total_items": 15,
    "total_pages": 1
  }
}
```

---

## Admin Workflows

### Login

```http
POST /admin/login
Content-Type: application/json

{
  "email": "admin@quantum-marketplace.com",
  "password": "AdminSecurePass123!"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "admin": {
    "id": "880e8400-e29b-41d4-a716-446655440000",
    "name": "Admin User",
    "email": "admin@quantum-marketplace.com",
    "role": "super_admin",
    "status": "active"
  }
}
```

### Suspend User

```http
POST /admin/users/{user_id}/suspend
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "reason": "Violation of terms of service"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "User suspended successfully"
}
```

### Deactivate Marketplace

```http
POST /admin/marketplaces/{marketplace_id}/deactivate
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "reason": "Terms of service violations"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Marketplace deactivated successfully"
}
```

### Get Audit Logs

```http
GET /admin/audit-logs?page=1&page_size=50&start_date=2024-03-01T00:00:00Z
Authorization: Bearer <admin_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "id": "990e8400-e29b-41d4-a716-446655440000",
      "actor_type": "user",
      "actor_id": "220e8400-e29b-41d4-a716-446655440000",
      "actor_name": "Jane Smith",
      "action": "post.created",
      "entity_type": "post",
      "entity_id": "550e8400-e29b-41d4-a716-446655440000",
      "entity_name": "Fresh Organic Tomatoes",
      "metadata": {},
      "created_at": "2024-03-15T14:30:00Z"
    }
  ],
  "pagination": {
    "current_page": 1,
    "page_size": 50,
    "total_items": 1000,
    "total_pages": 20
  }
}
```

---

## Error Handling

### Common Error Responses

#### 400 Bad Request
```json
{
  "success": false,
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid phone/email or password"
  }
}
```

#### 401 Unauthorized
```json
{
  "success": false,
  "error": {
    "code": "INVALID_TOKEN",
    "message": "Invalid or expired JWT token"
  }
}
```

#### 403 Forbidden
```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "You do not have permission to access this resource"
  }
}
```

#### 404 Not Found
```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Resource not found"
  }
}
```

#### 429 Too Many Requests
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded. Try again later."
  }
}
```

### Error Codes Reference

| Code | Description |
|------|-------------|
| `INVALID_CREDENTIALS` | Invalid login credentials |
| `PHONE_ALREADY_EXISTS` | Phone number already registered |
| `EMAIL_ALREADY_EXISTS` | Email already registered |
| `MAX_MARKETPLACES_REACHED` | User has reached maximum marketplace limit (5) |
| `INVALID_CODE` | Invalid marketplace code |
| `ALREADY_MEMBER` | User is already a member |
| `USER_BANNED` | User is banned from marketplace |
| `CANNOT_BAN_OWNER` | Cannot ban marketplace owner |
| `CANNOT_LEAVE_AS_OWNER` | Owner cannot leave their marketplace |
| `POST_ALREADY_CLOSED` | Post is already closed |
| `ORDER_LOCKED` | Order window has ended |
| `INVALID_TOKEN` | Invalid or expired token |
| `RATE_LIMIT_EXCEEDED` | Rate limit exceeded |
| `ACCOUNT_SUSPENDED` | User account is suspended |
| `NOT_AUTHORIZED` | User does not have required permissions |

---

## Rate Limiting

### Headers

API responses include rate limit information:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 97
X-RateLimit-Reset: 1710509400
```

### Rate Limit Tiers

| Endpoint Type | Rate Limit | Reset Period |
|------|------|------|
| Auth | 5 requests/minute | 60 seconds |
| Standard | 100 requests/minute | 60 seconds |
| Admin | 20 requests/minute | 60 seconds |

---

## Best Practices

### 1. Error Handling

Always check for errors and handle them appropriately:

```python
response = await client.post("/auth/login", json=data)

if response.status_code == 200:
    data = response.json()
    token = data["access_token"]
elif response.status_code == 401:
    print("Invalid credentials")
elif response.status_code == 429:
    print("Rate limit exceeded")
```

### 2. Pagination

Always use pagination for list endpoints:

```http
GET /marketplaces?page=1&page_size=20
```

### 3. Token Management

- Store tokens securely (not in plaintext)
- Refresh tokens before expiration
- Implement token timeout handling

### 4. Idempotency

For critical operations, use idempotency keys:

```http
POST /posts/{post_id}/close
X-Idempotency-Key: unique-key-123
```

### 5. Webhooks (Future)

Implement webhooks for real-time updates:

- `marketplace.created`
- `order.placed`
- `order.closed`
- `user.banned`

---

## API Status

- **Version**: 1.0.0
- **Status**: ✅ Ready for Implementation
- **Endpoints**: 41 total
- **Authentication**: JWT-based

## Support

For API support, contact: api@quantum-marketplace.com
