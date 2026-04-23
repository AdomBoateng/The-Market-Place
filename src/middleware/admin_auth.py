from fastapi import Request, HTTPException, status, Depends
from core.jwt import verify_token
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def get_current_admin(request: Request, token: str = None) -> dict:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    try:
        payload = verify_token(token)
        admin_id = payload.get("admin_id")
        is_admin = payload.get("is_admin", False)

        if not admin_id or not is_admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        from repositories.admin_repository import AdminRepository

        admin = AdminRepository.get_by_id(admin_id)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin not found",
            )

        if admin["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin account is suspended",
            )

        return admin
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
