from datetime import datetime
from src.database.session import supabase
from src.core.rls_context import set_current_user_id
from typing import List, Optional, Tuple
 
 
class MarketplaceRepository:
    @staticmethod
    async def check_marketplace_limit(user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .select("id", count="exact")
            .eq("owner_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) >= 5
 
    @staticmethod
    async def get_marketplace_by_id(marketplace_id: int, user_id: int = None):
        if user_id:
            set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .select("*")
            .eq("id", marketplace_id)
            .execute()
        )
        return response.data[0] if response.data else None
 
    @staticmethod
    async def get_marketplace_by_code(code: str, user_id: int = None):
        if user_id:
            set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .select("*")
            .eq("unique_code", code)
            .execute()
        )
        return response.data[0] if response.data else None
 
    @staticmethod
    async def get_user_active_marketplaces(user_id: int) -> List:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .select("*")
            .eq("owner_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return response.data
 
    @staticmethod
    async def check_already_member(marketplace_id: int, user_id: int) -> bool:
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
    async def check_banned(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("id")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "banned")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def get_user_role_in_marketplace(
        marketplace_id: int, user_id: int
    ) -> Tuple[Optional[str], Optional[str]]:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .select("role, status")
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        if response.data:
            return response.data[0]["role"], response.data[0]["status"]
        return None, None
 
    @staticmethod
    async def create_marketplace(
        owner_id: int,
        name: str,
        category_or_goods: str,
        terms: Optional[str],
    ):
        import uuid
 
        set_current_user_id(owner_id)
        marketplace = {
            "owner_id": owner_id,
            "name": name,
            "category_or_goods": category_or_goods,
            "terms_and_conditions": terms,
            "unique_code": uuid.uuid4().hex[:12],
            "status": "active",
        }
        response = await supabase.client.table("marketplaces").insert(marketplace).execute()
        created_marketplace = response.data[0] if response.data else None
 
        if created_marketplace:
            membership = {
                "marketplace_id": created_marketplace["id"],
                "user_id": owner_id,
                "role": "owner",
                "status": "active",
            }
            await supabase.client.table("marketplace_memberships").insert(
                membership
            ).execute()
 
        return created_marketplace
 
    @staticmethod
    async def join_marketplace(marketplace_id: int, user_id: int):
        set_current_user_id(user_id)
        membership = {
            "marketplace_id": marketplace_id,
            "user_id": user_id,
            "role": "buyer",
            "status": "active",
        }
        response = (
            await supabase.client.table("marketplace_memberships")
            .insert(membership)
            .execute()
        )
        return response.data[0] if response.data else None
 
    @staticmethod
    async def leave_marketplace(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .update({"status": "left", "left_at": datetime.utcnow().isoformat()})
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def update_marketplace(
        marketplace_id: int,
        name: Optional[str] = None,
        category_or_goods: Optional[str] = None,
        terms: Optional[str] = None,
        user_id: int = None,
    ):
        set_current_user_id(user_id)
        updates = {}
        if name is not None:
            updates["name"] = name
        if category_or_goods is not None:
            updates["category_or_goods"] = category_or_goods
        if terms is not None:
            updates["terms_and_conditions"] = terms
 
        if not updates:
            return None
 
        response = (
            await supabase.client.table("marketplaces")
            .update(updates)
            .eq("id", marketplace_id)
            .execute()
        )
        return response.data[0] if response.data else None
 
    @staticmethod
    async def soft_delete_marketplace(marketplace_id: int, user_id: int = None) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .update({"status": "deleted", "deleted_at": datetime.utcnow().isoformat()})
            .eq("id", marketplace_id)
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def ban_user(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .update({"status": "banned", "banned_at": datetime.utcnow().isoformat()})
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def unban_user(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplace_memberships")
            .update({"status": "active", "banned_at": None})
            .eq("marketplace_id", marketplace_id)
            .eq("user_id", user_id)
            .eq("status", "banned")
            .execute()
        )
        return len(response.data) > 0
 
    @staticmethod
    async def get_marketplace_members(
        marketplace_id: int, status: Optional[str] = None, user_id: int = None
    ) -> List:
        set_current_user_id(user_id)
        query = (
            supabase.client.table("marketplace_memberships")
            .select("*")
            .eq("marketplace_id", marketplace_id)
        )
        if status:
            query = query.eq("status", status)
        response = await query.execute()
        return response.data
 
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
    async def marketplace_exists(marketplace_id: int, user_id: int = None) -> bool:
        if user_id:
            set_current_user_id(user_id)
        response = (
            await supabase.client.table("marketplaces")
            .select("id")
            .eq("id", marketplace_id)
            .neq("status", "deleted")
            .execute()
        )
        return len(response.data) > 0

