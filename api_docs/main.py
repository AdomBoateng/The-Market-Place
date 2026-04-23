"""
Quantum Marketplace API

This module contains the FastAPI application setup with OpenAPI/Swagger integration.
"""

from fastapi import FastAPI, Depends, HTTPException, security
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
import os

# Configuration
APP_TITLE = "Quantum Marketplace API"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = """
Quantum Marketplace is a mobile-first marketplace platform where users can create and join code-based marketplaces.

## Authentication

All authenticated endpoints require a valid JWT token in the `Authorization` header:
```http
Authorization: Bearer <your_jwt_token>
```

## Rate Limiting

- **Auth endpoints**: 5 requests/minute
- **Standard endpoints**: 100 requests/minute  
- **Admin endpoints**: 20 requests/minute

## Implementation Order

Per PRD Section 15.11, endpoints are implemented in this order:
1. Authentication (6 endpoints)
2. Users (3 endpoints)
3. Marketplaces (9 endpoints)
4. Posts (6 endpoints)
5. Orders (5 endpoints)
6. Summaries (1 endpoint)
7. Admin (7 endpoints)

**Total: 41 endpoints**

## API Endpoints

### Authentication (Auth)
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Log in to an existing account
- `POST /auth/forgot-password` - Request password reset
- `POST /auth/reset-password` - Reset password using token
- `POST /auth/verify-phone` - Verify phone number with OTP
- `POST /auth/verify-email` - Verify email with token

### Users
- `GET /me` - Get current user profile
- `PATCH /me` - Update current user profile
- `GET /me/marketplaces` - Get user's marketplaces

### Marketplaces
- `POST /marketplaces` - Create a new marketplace
- `GET /marketplaces/:id` - Get marketplace details
- `PATCH /marketplaces/:id` - Update marketplace
- `DELETE /marketplaces/:id` - Soft delete marketplace
- `POST /marketplaces/join` - Join marketplace by code
- `POST /marketplaces/:id/leave` - Leave marketplace
- `GET /marketplaces/:id/members` - Get marketplace members
- `POST /marketplaces/:id/ban/:userId` - Ban a member
- `POST /marketplaces/:id/unban/:userId` - Unban a member

### Posts
- `POST /marketplaces/:id/posts` - Create a new post
- `GET /marketplaces/:id/posts` - List marketplace posts
- `GET /posts/:postId` - Get post details
- `PATCH /posts/:postId` - Update post
- `DELETE /posts/:postId` - Soft delete post
- `POST /posts/:postId/close` - Close a post manually

### Orders
- `POST /posts/:postId/orders` - Place an order
- `GET /posts/:postId/orders` - List buyer orders
- `GET /posts/:postId/orders/owner-view` - List all orders (owner)
- `PATCH /orders/:orderId` - Update order
- `DELETE /orders/:orderId` - Cancel order

### Summaries
- `GET /posts/:postId/summary` - Get order summary for post

### Admin
- `POST /admin/login` - Admin login
- `GET /admin/users` - List all users
- `GET /admin/marketplaces` - List all marketplaces
- `GET /admin/marketplaces/:id` - Get marketplace details (admin)
- `POST /admin/users/:id/suspend` - Suspend a user
- `POST /admin/marketplaces/:id/deactivate` - Deactivate a marketplace
- `GET /admin/audit-logs` - Get audit logs

## Key Features

- ✅ JWT-based authentication
- ✅ Role-based access control (Owner, Buyer, Admin)
- ✅ Soft deletes for data preservation
- ✅ Hidden order visibility (buyer privacy)
- ✅ Timed order windows with auto-closure
- ✅ Audit logging for compliance
- ✅ Rate limiting for API protection

## Error Codes

Common error codes returned by the API:
- `INVALID_CREDENTIALS` - Invalid login credentials
- `MAX_MARKETPLACES_REACHED` - User has reached marketplace limit
- `POST_ALREADY_CLOSED` - Cannot modify a closed post
- `ORDER_LOCKED` - Order window has ended
- `USER_BANNED` - User is banned from marketplace
- `CANNOT_SUSPEND_ADMIN` - Admin accounts cannot be suspended
"""

app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    contact={
        "name": "Quantum Marketplace API Support",
        "email": "api@quantum-marketplace.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
oauth2_scheme = security.OAuth2PasswordBearer(tokenUrl="/auth/login")
API_KEY = os.getenv("API_KEY", "your-api-key-here")


# Health check
@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint for monitoring.
    Returns API status and version.
    """
    return {
        "status": "healthy",
        "version": APP_VERSION,
        "description": APP_TITLE,
    }


@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint redirects to documentation.
    """
    return {
        "message": "Welcome to Quantum Marketplace API",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": APP_VERSION,
    }


def custom_openapi():
    """
    Custom OpenAPI schema generation.
    Add server URLs and tag metadata.
    """
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=APP_TITLE,
        version=APP_VERSION,
        description=APP_DESCRIPTION,
        routes=app.routes,
    )

    # Add servers
    openapi_schema["servers"] = [
        {
            "url": "https://api.quantum-marketplace.com/v1",
            "description": "Production server",
        },
        {
            "url": "https://staging-api.quantum-marketplace.com/v1",
            "description": "Staging server",
        },
        {"url": "http://localhost:8000/v1", "description": "Local development server"},
    ]

    # Add rate limiting info to metadata
    openapi_schema["x-ratelimit"] = {
        "auth": {"requests_per_minute": 5, "description": "Authentication endpoints"},
        "standard": {
            "requests_per_minute": 100,
            "description": "Standard API endpoints",
        },
        "admin": {"requests_per_minute": 20, "description": "Admin endpoints"},
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

# Import and include routers (to be implemented)
# from api.routers import auth, users, marketplaces, posts, orders, admin

# app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
# app.include_router(users.router, prefix="/users", tags=["Users"])
# app.include_router(marketplaces.router, prefix="/marketplaces", tags=["Marketplaces"])
# app.include_router(posts.router, prefix="/posts", tags=["Posts"])
# app.include_router(orders.router, prefix="/orders", tags=["Orders"])
# app.include_router(admin.router, prefix="/admin", tags=["Admin"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
