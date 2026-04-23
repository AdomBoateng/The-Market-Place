from src.database.session import supabase
from typing import List, Optional


class MembershipRepository:
    @staticmethod
    def check_marketplace_member(marketplace_id: int, user_id: int) -> bool:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def get_user_role(marketplace_id: int, user_id: int) -> Optional[str]:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("role")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        return response.data[0]["role"] if response.data else None

    @staticmethod
    def get_user_status(marketplace_id: int, user_id: int) -> Optional[str]:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("status")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        return response.data[0]["status"] if response.data else None

    @staticmethod
    def is_owner(marketplace_id: int, user_id: int) -> bool:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("role", "owner")
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def is_buyer(marketplace_id: int, user_id: int) -> bool:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("role", "buyer")
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def can_view_marketplace(marketplace_id: int, user_id: int) -> bool:
        return MembershipRepository.check_marketplace_member(marketplace_id, user_id)

    @staticmethod
    def get_member_count(marketplace_id: int, status: str = "active") -> int:
        response = (
            supabase.client.table("marketplace_memberships")
            .select("id", count="exact")
            .eq("marketplace_id", marketplace_id)
            .eq("status", status)
            .execute()
        )
        return len(response.data) if response.count else 0

    @staticmethod
    def update_role(marketplace_id: int, user_id: int, new_role: str) -> bool:
        response = (
            supabase.client.table("marketplace_memberships")
            .update({"role": new_role})
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def demote_owner(marketplace_id: int, user_id: int) -> bool:
        if not MembershipRepository.is_owner(marketplace_id, user_id):
            return False

        member_count = MembershipRepository.get_member_count(marketplace_id, "owner")
        if member_count <= 1:
            return False

        return MembershipRepository.update_role(marketplace_id, user_id, "buyer")
