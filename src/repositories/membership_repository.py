from src.database.session import supabase
from src.core.rls_context import set_current_user_id
from typing import List, Optional
 
 
class MembershipRepository:
    @staticmethod
    async def check_marketplace_member(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def get_user_role(marketplace_id: int, user_id: int) -> Optional[str]:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("role")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        return response.data[0]["role"] if response.data else None
 
    @staticmethod
    async def get_user_status(marketplace_id: int, user_id: int) -> Optional[str]:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("status")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        return response.data[0]["status"] if response.data else None
 
    @staticmethod
    async def is_owner(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("role", "owner")
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def is_buyer(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("role", "buyer")
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def can_view_marketplace(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        return await MembershipRepository.check_marketplace_member(marketplace_id, user_id)
 
    @staticmethod
    async def get_member_count(marketplace_id: int, status: str = "active") -> int:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("id", count="exact")
            .eq("marketplace_id", marketplace_id)
            .eq("status", status)
            .execute()
        )
        return len(response.data) if response.count else 0
 
    @staticmethod
    async def update_role(marketplace_id: int, user_id: int, new_role: str) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .update({"role": new_role})
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def demote_owner(marketplace_id: int, user_id: int) -> bool:
        if not await MembershipRepository.is_owner(marketplace_id, user_id):
            return False
 
        member_count = await MembershipRepository.get_member_count(marketplace_id, "owner")
        if member_count <= 1:
            return False
 
        return await MembershipRepository.update_role(marketplace_id, user_id, "buyer")

