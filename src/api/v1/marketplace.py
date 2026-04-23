from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import Optional

from src.database.session import supabase
from schemas.marketplace import (
    MarketplaceCreateRequest,
    MarketplaceResponse,
    MarketplaceJoinRequest,
    BanRequest,
    UnbanRequest,
)
from schemas.membership import (
    PermissionCheckRequest,
    PermissionCheckResponse,
    RoleUpdateRequest,
)
from services.marketplace_service import (
    create_marketplace,
    get_marketplace,
    update_marketplace,
    delete_marketplace,
    join_marketplace,
    leave_marketplace,
    get_marketplace_members,
    ban_user,
    unban_user,
)
from services.permission_service import PermissionService
from middleware.rate_limit import rate_limit_middleware
from middleware.permissions import verify_user_has_permission
from core.jwt import verify_token
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/marketplaces", tags=["Marketplaces"])


def get_current_user(token: Optional[str] = None):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    try:
        payload = verify_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        from models.user import User

        result = (
            supabase.client.table("users")
            .select("id, full_name, email")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = result.data
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
        }
    except Exception as e:
        logger.error(f"Token verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


@router.get("/{marketplace_id}/permissions")
async def check_permissions(
    request: Request,
    marketplace_id: int,
    permission_request: PermissionCheckRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "check_permissions")

    try:
        allowed = await PermissionService.can_user_perform_action(
            supabase.client,
            current_user["id"],
            marketplace_id,
            permission_request.action,
        )

        from repositories.membership_repository import MembershipRepository

        role = MembershipRepository.get_user_role(
            supabase.client, marketplace_id, current_user["id"]
        )

        permissions = {}
        if role == "owner":
            permissions = await PermissionService.get_owner_permissions(
                supabase.client, marketplace_id
            )
        elif role == "buyer":
            permissions = await PermissionService.get_buyer_permissions(
                supabase.client, marketplace_id, current_user["id"]
            )

        return PermissionCheckResponse(
            allowed=allowed,
            role=role or "none",
            permissions=permissions,
        )
    except Exception as e:
        logger.error(f"Permission check failed: {str(e)}")
        raise


@router.post("", response_model=MarketplaceResponse)
async def create_marketplace_endpoint(
    request: Request,
    marketplace_request: MarketplaceCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "create_marketplace")

    try:
        result = await create_marketplace(
            supabase.client, current_user["id"], marketplace_request
        )
        logger.info(f"Marketplace created: {result.id} by user: {current_user['id']}")
        return result
    except Exception as e:
        logger.error(f"Marketplace creation failed: {str(e)}")
        raise


@router.get("/{marketplace_id}", response_model=MarketplaceResponse)
async def get_marketplace_endpoint(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_marketplace")

    try:
        result = await get_marketplace(
            supabase.client, current_user["id"], marketplace_id
        )
        return result
    except Exception as e:
        logger.error(f"Get marketplace failed: {str(e)}")
        raise


@router.patch("/{marketplace_id}", response_model=MarketplaceResponse)
async def update_marketplace_endpoint(
    request: Request,
    marketplace_id: int,
    marketplace_request: MarketplaceCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "update_marketplace")

    try:
        result = await update_marketplace(
            supabase.client,
            current_user["id"],
            marketplace_id,
            marketplace_request,
        )
        logger.info(f"Marketplace updated: {marketplace_id}")
        return result
    except Exception as e:
        logger.error(f"Marketplace update failed: {str(e)}")
        raise


@router.delete("/{marketplace_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_marketplace_endpoint(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "delete_marketplace")

    try:
        await delete_marketplace(supabase.client, current_user["id"], marketplace_id)
        logger.info(f"Marketplace deleted: {marketplace_id}")
    except Exception as e:
        logger.error(f"Marketplace deletion failed: {str(e)}")
        raise


@router.post("/join", response_model=MarketplaceResponse)
async def join_marketplace_endpoint(
    request: Request,
    marketplace_request: MarketplaceJoinRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "join_marketplace")

    try:
        result = await join_marketplace(
            supabase.client, current_user["id"], marketplace_request
        )
        logger.info(f"User joined marketplace: {result.id}")
        return result
    except Exception as e:
        logger.error(f"Marketplace join failed: {str(e)}")
        raise


@router.post("/{marketplace_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
async def leave_marketplace_endpoint(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "leave_marketplace")

    try:
        await leave_marketplace(supabase.client, current_user["id"], marketplace_id)
        logger.info(f"User left marketplace: {marketplace_id}")
    except Exception as e:
        logger.error(f"Marketplace leave failed: {str(e)}")
        raise


@router.get("/{marketplace_id}/members", response_model=list)
async def get_marketplace_members_endpoint(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_marketplace_members")

    try:
        result = await get_marketplace_members(
            supabase.client, current_user["id"], marketplace_id
        )
        return result
    except Exception as e:
        logger.error(f"Get marketplace members failed: {str(e)}")
        raise


@router.post("/{marketplace_id}/ban", status_code=status.HTTP_204_NO_CONTENT)
async def ban_user_endpoint(
    request: Request,
    marketplace_id: int,
    ban_request: BanRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "ban_user")

    try:
        await ban_user(supabase.client, current_user["id"], marketplace_id, ban_request)
        logger.info(
            f"User banned: {ban_request.user_id} from marketplace: {marketplace_id}"
        )
    except Exception as e:
        logger.error(f"Ban user failed: {str(e)}")
        raise


@router.post("/{marketplace_id}/unban", status_code=status.HTTP_204_NO_CONTENT)
async def unban_user_endpoint(
    request: Request,
    marketplace_id: int,
    unban_request: UnbanRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "unban_user")

    try:
        await unban_user(
            supabase.client, current_user["id"], marketplace_id, unban_request
        )
        logger.info(
            f"User unbanned: {unban_request.user_id} from marketplace: {marketplace_id}"
        )
    except Exception as e:
        logger.error(f"Unban user failed: {str(e)}")
        raise


@router.patch("/{marketplace_id}/members/{user_id}/role", response_model=dict)
async def update_member_role_endpoint(
    request: Request,
    marketplace_id: int,
    user_id: int,
    role_request: RoleUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "update_member_role")

    try:
        from repositories.membership_repository import MembershipRepository

        if not MembershipRepository.is_owner(
            supabase.client, marketplace_id, current_user["id"]
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only marketplace owners can update member roles",
            )

        if role_request.new_role == "owner":
            if not MembershipRepository.is_owner(
                supabase.client, marketplace_id, current_user["id"]
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only marketplace owners can promote users to owner",
                )

            if MembershipRepository.is_owner(supabase.client, marketplace_id, user_id):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User is already an owner",
                )

            demote_success = MembershipRepository.demote_owner(
                supabase.client, marketplace_id, current_user["id"]
            )
            if not demote_success:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot demote yourself - you are the only owner",
                )

        MembershipRepository.update_role(
            supabase.client, marketplace_id, user_id, role_request.new_role
        )

        logger.info(
            f"User role updated: {user_id} to {role_request.new_role} in marketplace: {marketplace_id}"
        )

        return {"success": True, "user_id": user_id, "new_role": role_request.new_role}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Role update failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update role",
        )


@router.get("/{marketplace_id}/members/owners", response_model=list)
async def get_owners_endpoint(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_owners")

    try:
        from repositories.membership_repository import MembershipRepository

        owners = MembershipRepository.get_owners_of_marketplace(
            supabase.client, marketplace_id
        )

        return [
            {
                "user_id": owner.id,
                "full_name": owner.full_name,
                "email": owner.email,
            }
            for owner in owners
        ]
    except Exception as e:
        logger.error(f"Get owners failed: {str(e)}")
        raise
