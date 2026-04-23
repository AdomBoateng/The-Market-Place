from schemas.admin import (
    AdminLoginRequest,
    AdminRegisterRequest,
    SuspendUserRequest,
    DeactivateMarketplaceRequest,
    AuditLogFilter,
)
from repositories.admin_repository import AdminRepository
from core.jwt import create_access_token, create_refresh_token
from datetime import timedelta
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)


async def admin_login(request: AdminLoginRequest) -> dict:
    admin = AdminRepository.get_admin_by_email(request.email)

    if not admin:
        raise ValueError("Invalid credentials")

    if not admin.verify_password(request.password):
        raise ValueError("Invalid credentials")

    if admin.status != "active":
        raise ValueError("Admin account is suspended")

    access_token = create_access_token(
        data={"admin_id": admin.id, "is_admin": True},
        expires_delta=timedelta(minutes=settings.access_token_expiry_minutes),
    )
    refresh_token = create_refresh_token(
        data={"admin_id": admin.id, "is_admin": True},
        expires_delta=timedelta(days=settings.refresh_token_expiry_days),
    )

    logger.info(f"Admin logged in: {admin.email}")

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "admin": admin.to_dict(),
    }


async def admin_register(request: AdminRegisterRequest) -> dict:
    existing_admin = AdminRepository.get_admin_by_email(request.email)

    if existing_admin:
        raise ValueError("Admin with this email already exists")

    admin = AdminRepository.create_admin(request)

    access_token = create_access_token(
        data={"admin_id": admin.id, "is_admin": True},
        expires_delta=timedelta(minutes=settings.access_token_expiry_minutes),
    )
    refresh_token = create_refresh_token(
        data={"admin_id": admin.id, "is_admin": True},
        expires_delta=timedelta(days=settings.refresh_token_expiry_days),
    )

    logger.info(f"Admin registered: {admin.email}")

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "admin": admin.to_dict(),
    }


async def get_all_admins() -> list:
    admins = AdminRepository.get_all_admins()
    return [admin.to_dict() for admin in admins]


async def suspend_admin(admin_id: int, suspend: bool) -> dict:
    admin = AdminRepository.suspend_admin(admin_id, suspend)

    if not admin:
        raise ValueError("Admin not found")

    logger.info(f"Admin {'suspended' if suspend else 'activated'}: {admin.email}")

    return admin.to_dict()


async def get_all_users() -> list:
    users = AdminRepository.get_all_users()
    return [user.to_dict() for user in users]


async def get_user_by_id(user_id: int) -> dict:
    user = AdminRepository.get_user_by_id(user_id)

    if not user:
        raise ValueError("User not found")

    return user.to_dict()


async def suspend_user(user_id: int, suspend: bool) -> dict:
    user = AdminRepository.suspend_user(user_id, suspend)

    if not user:
        raise ValueError("User not found")

    logger.info(f"User {'suspended' if suspend else 'activated'}: {user.email}")

    return user.to_dict()


async def get_all_marketplaces() -> list:
    marketplaces = AdminRepository.get_all_marketplaces()
    return [m.to_dict() for m in marketplaces]


async def get_marketplace_by_id(marketplace_id: int) -> dict:
    marketplace = AdminRepository.get_marketplace_by_id(marketplace_id)

    if not marketplace:
        raise ValueError("Marketplace not found")

    return marketplace.to_dict()


async def deactivate_marketplace(marketplace_id: int, deactivate: bool) -> dict:
    marketplace = AdminRepository.deactivate_marketplace(marketplace_id, deactivate)

    if not marketplace:
        raise ValueError("Marketplace not found")

    logger.info(
        f"Marketplace {'deactivated' if deactivate else 'reactivated'}: {marketplace_id}"
    )

    return marketplace.to_dict()


async def get_marketplace_members(marketplace_id: int) -> list:
    members = AdminRepository.get_marketplace_members(marketplace_id)

    return [
        {
            "user_id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "phone_number": user["phone_number"],
            "role": membership["role"],
            "joined_at": membership["joined_at"].isoformat()
            if membership["joined_at"]
            else None,
        }
        for user, membership in members
    ]


async def get_audit_logs(filter_params: AuditLogFilter) -> dict:
    logs = AdminRepository.get_audit_logs(
        actor_type=filter_params.actor_type,
        entity_type=filter_params.entity_type,
        action=filter_params.action,
        start_date=filter_params.start_date,
        end_date=filter_params.end_date,
        page=filter_params.page,
        page_size=filter_params.page_size,
    )
    total = AdminRepository.get_audit_logs_count(
        actor_type=filter_params.actor_type,
        entity_type=filter_params.entity_type,
        action=filter_params.action,
        start_date=filter_params.start_date,
        end_date=filter_params.end_date,
    )

    return {
        "logs": [log.to_dict() for log in logs],
        "total": total,
        "page": filter_params.page,
        "page_size": filter_params.page_size,
    }


async def get_dashboard_metrics() -> dict:
    return AdminRepository.get_dashboard_metrics()
