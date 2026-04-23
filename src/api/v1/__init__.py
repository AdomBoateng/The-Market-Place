from src.api.v1.auth import router as auth_router
from src.api.v1.marketplace import router as marketplace_router
from src.api.v1.post import router as post_router
from src.api.v1.images import router as images_router
from src.api.v1.profiles import router as profiles_router

__all__ = [
    "auth_router",
    "marketplace_router",
    "post_router",
    "images_router",
    "profiles_router",
]
