from typing import List
from fastapi import HTTPException, status
from repositories.marketplace_repository import MarketplaceRepository
from schemas.marketplace import (
    MarketplaceCreateRequest,
    MarketplaceResponse,
    MarketplaceDetailResponse,
    MarketplaceMembershipResponse,
    BanRequest,
    UnbanRequest,
)


def _format_datetime(dt):
    if dt is None:
        return None
    if isinstance(dt, str):
        return dt
    return dt.isoformat()


async def create_marketplace(
    supabase, user_id: int, request: MarketplaceCreateRequest
) -> MarketplaceResponse:
    if MarketplaceRepository.check_marketplace_limit(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Users can create maximum 5 active marketplaces",
        )

    marketplace = MarketplaceRepository.create_marketplace(
        user_id,
        request.name,
        request.category_or_goods,
        request.terms_and_conditions,
    )

    return MarketplaceResponse(
        id=marketplace["id"],
        name=marketplace["name"],
        category_or_goods=marketplace["category_or_goods"],
        unique_code=marketplace["unique_code"],
        status=marketplace["status"],
        created_at=_format_datetime(marketplace.get("created_at")),
        updated_at=_format_datetime(marketplace.get("updated_at")),
        deleted_at=_format_datetime(marketplace.get("deleted_at")),
    )


async def get_marketplace(
    supabase, user_id: int, marketplace_id: int
) -> MarketplaceDetailResponse:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace has been deleted",
        )

    role, membership_status = MarketplaceRepository.get_user_role_in_marketplace(
        marketplace_id, user_id
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if membership_status == "banned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have been banned from this marketplace",
        )

    return MarketplaceDetailResponse(
        id=marketplace["id"],
        name=marketplace["name"],
        category_or_goods=marketplace["category_or_goods"],
        terms_and_conditions=marketplace["terms_and_conditions"],
        unique_code=marketplace["unique_code"],
        status=marketplace["status"],
        owner_id=marketplace["owner_id"],
        owner_name="Unknown",
        created_at=_format_datetime(marketplace.get("created_at")),
        updated_at=_format_datetime(marketplace.get("updated_at")),
        deleted_at=_format_datetime(marketplace.get("deleted_at")),
    )


async def update_marketplace(
    supabase, user_id: int, marketplace_id: int, request: MarketplaceCreateRequest
) -> MarketplaceResponse:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if not MarketplaceRepository.is_owner(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can update this marketplace",
        )

    updated_marketplace = MarketplaceRepository.update_marketplace(
        marketplace_id,
        request.name,
        request.category_or_goods,
        request.terms_and_conditions,
    )

    return MarketplaceResponse(
        id=updated_marketplace["id"],
        name=updated_marketplace["name"],
        category_or_goods=updated_marketplace["category_or_goods"],
        unique_code=updated_marketplace["unique_code"],
        status=updated_marketplace["status"],
        created_at=_format_datetime(updated_marketplace.get("created_at")),
        updated_at=_format_datetime(updated_marketplace.get("updated_at")),
        deleted_at=_format_datetime(updated_marketplace.get("deleted_at")),
    )


async def delete_marketplace(supabase, user_id: int, marketplace_id: int) -> None:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if not MarketplaceRepository.is_owner(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can delete this marketplace",
        )

    if not MarketplaceRepository.soft_delete_marketplace(marketplace_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to delete marketplace",
        )


async def join_marketplace(
    supabase, user_id: int, request: MarketplaceCreateRequest
) -> MarketplaceResponse:
    marketplace = MarketplaceRepository.get_marketplace_by_code(request.code)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace has been deleted",
        )

    if MarketplaceRepository.check_already_member(marketplace.id, user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already a member of this marketplace",
        )

    if MarketplaceRepository.check_banned(marketplace.id, user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have been banned from this marketplace",
        )

    MarketplaceRepository.join_marketplace(marketplace.id, user_id)

    return MarketplaceResponse(
        id=marketplace["id"],
        name=marketplace["name"],
        category_or_goods=marketplace["category_or_goods"],
        unique_code=marketplace["unique_code"],
        status=marketplace["status"],
        created_at=_format_datetime(marketplace.get("created_at")),
        updated_at=_format_datetime(marketplace.get("updated_at")),
        deleted_at=_format_datetime(marketplace.get("deleted_at")),
    )


async def leave_marketplace(supabase, user_id: int, marketplace_id: int) -> None:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    role, membership_status = MarketplaceRepository.get_user_role_in_marketplace(
        marketplace_id, user_id
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if membership_status == "banned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have been banned from this marketplace",
        )

    if role == "owner":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Owners cannot leave their own marketplace",
        )

    if not MarketplaceRepository.leave_marketplace(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to leave marketplace",
        )


async def get_marketplace_members(
    supabase, user_id: int, marketplace_id: int
) -> List[MarketplaceMembershipResponse]:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    role, membership_status = MarketplaceRepository.get_user_role_in_marketplace(
        marketplace_id, user_id
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if membership_status == "banned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have been banned from this marketplace",
        )

    members = MarketplaceRepository.get_marketplace_members(marketplace_id)

    results = []
    for membership in members:
        results.append(
            MarketplaceMembershipResponse(
                id=membership["id"],
                user_id=membership["user_id"],
                full_name="Unknown",
                phone_number=membership["phone_number"]
                if membership.get("phone_number")
                else "Unknown",
                role=membership["role"],
                status=membership["status"],
                joined_at=_format_datetime(membership.get("joined_at")),
                left_at=_format_datetime(membership.get("left_at")),
                banned_at=_format_datetime(membership.get("banned_at")),
            )
        )

    return results


async def ban_user(
    supabase, user_id: int, marketplace_id: int, request: BanRequest
) -> None:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if not MarketplaceRepository.is_owner(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can ban users",
        )

    if not MarketplaceRepository.ban_user(marketplace_id, request.user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already banned or not a member",
        )


async def unban_user(
    supabase, user_id: int, marketplace_id: int, request: UnbanRequest
) -> None:
    marketplace = MarketplaceRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if not MarketplaceRepository.is_owner(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can unban users",
        )

    if not MarketplaceRepository.unban_user(marketplace_id, request.user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not banned",
        )
