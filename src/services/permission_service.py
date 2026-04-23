from fastapi import HTTPException, status
from models.marketplace import Marketplace, MarketplaceMembership
from models.user import User
from repositories.membership_repository import MembershipRepository
from repositories.marketplace_repository import MarketplaceRepository


class PermissionService:
    @staticmethod
    async def can_user_perform_action(
        supabase,
        user_id: int,
        marketplace_id: int,
        action: str,
    ) -> bool:
        if not MarketplaceRepository.marketplace_exists(marketplace_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Marketplace not found",
            )

        if not MembershipRepository.check_marketplace_member(
            supabase.client, marketplace_id, user_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this marketplace",
            )

        if (
            MembershipRepository.get_user_status(
                supabase.client, marketplace_id, user_id
            )
            == "banned"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You have been banned from this marketplace",
            )

        if action == "create_post":
            return MembershipRepository.is_buyer(
                supabase.client, marketplace_id, user_id
            )

        if action == "edit_marketplace":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "delete_marketplace":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "ban_user":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "view_all_orders":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "contact_buyers":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "view_summary":
            return MembershipRepository.is_owner(
                supabase.client, marketplace_id, user_id
            )

        if action == "place_order":
            return MembershipRepository.is_buyer(
                supabase.client, marketplace_id, user_id
            )

        if action == "view_public_content":
            return MembershipRepository.is_buyer(
                supabase.client, marketplace_id, user_id
            )

        return False

    @staticmethod
    async def get_owner_permissions(supabase, marketplace_id: int) -> dict:
        if not MarketplaceRepository.marketplace_exists(marketplace_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Marketplace not found",
            )

        return {
            "can_create_marketplace": False,
            "can_edit_marketplace": True,
            "can_delete_marketplace": True,
            "can_create_post": True,
            "can_create_timed_sales": True,
            "can_view_all_orders": True,
            "can_ban_users": True,
            "can_contact_buyers": True,
            "can_view_summary": True,
        }

    @staticmethod
    async def get_buyer_permissions(
        supabase, marketplace_id: int, user_id: int
    ) -> dict:
        if not MembershipRepository.check_marketplace_member(
            supabase.client, marketplace_id, user_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this marketplace",
            )

        if (
            MembershipRepository.get_user_status(
                supabase.client, marketplace_id, user_id
            )
            == "banned"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You have been banned from this marketplace",
            )

        return {
            "can_create_marketplace": False,
            "can_edit_marketplace": False,
            "can_delete_marketplace": False,
            "can_join_marketplace": True,
            "can_leave_marketplace": True,
            "can_create_post": False,
            "can_create_timed_sales": False,
            "can_view_all_orders": False,
            "can_view_public_orders": True,
            "can_place_order": True,
            "can_choose_visibility": True,
            "can_contact_owner": True,
            "can_view_summary": True,
        }

    @staticmethod
    async def get_all_permissions_summary(supabase, user_id: int) -> dict:
        owned_marketplaces = MarketplaceRepository.get_user_active_marketplaces(user_id)

        return {
            "owned_marketplaces": [
                {"id": m["id"], "name": m["name"]} for m in owned_marketplaces
            ],
            "member_marketplaces": [],
        }
