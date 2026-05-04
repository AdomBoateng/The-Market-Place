from src.database.session import supabase
from src.core.rls_context import set_current_user_id
from typing import Optional


class AdminRepository:
    @staticmethod
    def get_admin_by_email(email: str, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("admins").select("*").eq("email", email).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_admin_by_id(admin_id: int, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("admins").select("*").eq("id", admin_id).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def create_admin(admin_data, user_id: int = None):
        set_current_user_id(user_id)
        admin = {
            "name": admin_data.name,
            "email": admin_data.email,
            "role": admin_data.role,
            "status": "active",
        }
        response = supabase.client.table("admins").insert(admin).execute()
        return response.data[0] if response.data else None

    @staticmethod
    def get_all_admins(user_id: int = None) -> list:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("admins")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return response.data

    @staticmethod
    def suspend_admin(admin_id: int, suspend: bool, user_id: int = None):
        set_current_user_id(user_id)
        status = "suspended" if suspend else "active"
        response = (
            supabase.client.table("admins")
            .update({"status": status})
            .eq("id", admin_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_all_users(user_id: int = None) -> list:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("users")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return response.data

    @staticmethod
    def get_user_by_id(user_id: int, user_id_as_param: int = None):
        set_current_user_id(user_id_as_param)
        response = (
            supabase.client.table("users").select("*").eq("id", user_id).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def suspend_user(user_id: int, suspend: bool, user_id_as_param: int = None):
        set_current_user_id(user_id_as_param)
        status = "suspended" if suspend else "active"
        response = (
            supabase.client.table("users")
            .update({"status": status})
            .eq("id", user_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_all_marketplaces(user_id: int = None) -> list:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("marketplaces")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return response.data

    @staticmethod
    def get_marketplace_by_id(marketplace_id: int, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("marketplaces")
            .select("*")
            .eq("id", marketplace_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def deactivate_marketplace(marketplace_id: int, deactivate: bool, user_id: int = None):
        set_current_user_id(user_id)
        status = "suspended" if deactivate else "active"
        response = (
            supabase.client.table("marketplaces")
            .update({"status": status})
            .eq("id", marketplace_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_marketplace_members(marketplace_id: int, user_id: int = None) -> list:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("marketplace_memberships")
            .select("users:marketplace_id(id, full_name, email, phone_number)")
            .eq("marketplace_id", marketplace_id)
            .eq("status", "active")
            .execute()
        )
        return response.data

    @staticmethod
    def get_audit_logs(
        actor_type: str = None,
        entity_type: str = None,
        action: str = None,
        start_date: str = None,
        end_date: str = None,
        page: int = 1,
        page_size: int = 50,
        user_id: int = None,
    ) -> list:
        set_current_user_id(user_id)
        query = (
            supabase.client.table("audit_logs")
            .select("*")
            .order("created_at", desc=True)
        )

        if actor_type:
            query = query.eq("actor_type", actor_type)
        if entity_type:
            query = query.eq("entity_type", entity_type)
        if action:
            query = query.eq("action", action)
        if start_date:
            query = query.gte("created_at", start_date)
        if end_date:
            query = query.lte("created_at", end_date)

        offset = (page - 1) * page_size
        response = query.range(offset, offset + page_size - 1).execute()
        return response.data

    @staticmethod
    def get_audit_logs_count(
        actor_type: str = None,
        entity_type: str = None,
        action: str = None,
        start_date: str = None,
        end_date: str = None,
        user_id: int = None,
    ) -> int:
        set_current_user_id(user_id)
        query = supabase.client.table("audit_logs").select("*", count="exact")

        if actor_type:
            query = query.eq("actor_type", actor_type)
        if entity_type:
            query = query.eq("entity_type", entity_type)
        if action:
            query = query.eq("action", action)
        if start_date:
            query = query.gte("created_at", start_date)
        if end_date:
            query = query.lte("created_at", end_date)

        return query.execute().count or 0

    @staticmethod
    def get_dashboard_metrics(user_id: int = None) -> dict:
        set_current_user_id(user_id)
        total_users = (
            supabase.client.table("users").select("id", count="exact").execute()
        )
        total_marketplaces = (
            supabase.client.table("marketplaces").select("id", count="exact").execute()
        )
        active_marketplaces = (
            supabase.client.table("marketplaces")
            .select("id", count="exact")
            .eq("status", "active")
            .execute()
        )
        banned_users = (
            supabase.client.table("users")
            .select("id", count="exact")
            .eq("status", "suspended")
            .execute()
        )
        flagged_marketplaces = (
            supabase.client.table("marketplaces")
            .select("id", count="exact")
            .eq("status", "suspended")
            .execute()
        )

        return {
            "total_users": total_users.count or 0,
            "total_marketplaces": total_marketplaces.count or 0,
            "active_marketplaces": active_marketplaces.count or 0,
            "banned_users": banned_users.count or 0,
            "flagged_marketplaces": flagged_marketplaces.count or 0,
        }
