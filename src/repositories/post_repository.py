from src.database.session import supabase
from src.core.rls_context import set_current_user_id
from typing import List, Optional
from datetime import datetime


class PostRepository:
    @staticmethod
    def get_sale_post_by_id(post_id: int, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts").select("*").eq("id", post_id).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_sale_post_by_marketplace(
        marketplace_id: int, status: Optional[str] = None, user_id: int = None
    ) -> List:
        set_current_user_id(user_id)
        query = (
            supabase.client.table("sale_posts")
            .select("*")
            .eq("marketplace_id", marketplace_id)
        )
        if status:
            query = query.eq("status", status)
        response = query.execute()
        return response.data

    @staticmethod
    def create_sale_post(
        marketplace_id: int,
        owner_id: int,
        post_type: str,
        title: str,
        description: Optional[str],
        image_urls: Optional[List[str]],
        payment_method: Optional[str],
        payment_timing: Optional[str],
        start_time: Optional[datetime],
        end_time: Optional[datetime],
    ):
        set_current_user_id(owner_id)
        post = {
            "marketplace_id": marketplace_id,
            "owner_id": owner_id,
            "post_type": post_type,
            "title": title,
            "description": description,
            "image_urls": str(image_urls) if image_urls else None,
            "payment_method": payment_method,
            "payment_timing": payment_timing,
            "start_time": start_time.isoformat() if start_time else None,
            "end_time": end_time.isoformat() if end_time else None,
            "status": "active",
        }
        response = supabase.client.table("sale_posts").insert(post).execute()
        return response.data[0] if response.data else None

    @staticmethod
    def update_sale_post(
        post_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        image_urls: Optional[List[str]] = None,
        payment_method: Optional[str] = None,
        payment_timing: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        user_id: int = None,
    ):
        set_current_user_id(user_id)
        updates = {}
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if image_urls is not None:
            updates["image_urls"] = str(image_urls) if image_urls else None
        if payment_method is not None:
            updates["payment_method"] = payment_method
        if payment_timing is not None:
            updates["payment_timing"] = payment_timing
        if start_time is not None:
            updates["start_time"] = start_time.isoformat()
        if end_time is not None:
            updates["end_time"] = end_time.isoformat()

        if not updates:
            return None

        response = (
            supabase.client.table("sale_posts")
            .update(updates)
            .eq("id", post_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def close_sale_post(post_id: int, status: str, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .update({"status": status})
            .eq("id", post_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_orders_by_post(post_id: int, visibility: Optional[str] = None, user_id: int = None) -> List:
        set_current_user_id(user_id)
        query = supabase.client.table("orders").select("*").eq("post_id", post_id)
        if visibility:
            query = query.eq("visibility", visibility)
        response = query.execute()
        return response.data

    @staticmethod
    def get_orders_for_buyer(
        post_id: int, buyer_id: int, visibility: Optional[str] = None, user_id: int = None
    ) -> List:
        set_current_user_id(user_id)
        query = (
            supabase.client.table("orders")
            .select("*")
            .eq("post_id", post_id)
            .eq("buyer_id", buyer_id)
        )
        if visibility:
            query = query.eq("visibility", visibility)
        response = query.execute()
        return response.data

    @staticmethod
    def create_order(
        marketplace_id: int,
        post_id: int,
        buyer_id: int,
        order_text: str,
        visibility: str,
        status: str = "pending",
        user_id: int = None,
    ):
        set_current_user_id(user_id)
        order = {
            "marketplace_id": marketplace_id,
            "post_id": post_id,
            "buyer_id": buyer_id,
            "order_text": order_text,
            "visibility": visibility,
            "status": status,
        }
        response = supabase.client.table("orders").insert(order).execute()
        return response.data[0] if response.data else None

    @staticmethod
    def update_order_status(order_id: int, status: str, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("orders")
            .update({"status": status})
            .eq("id", order_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def soft_delete_post(post_id: int, user_id: int = None) -> bool:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .update({"status": "deleted"})
            .eq("id", post_id)
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def check_marketplace_owner(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("marketplaces")
            .select("id")
            .eq("id", marketplace_id)
            .eq("owner_id", user_id)
            .eq("status", "active")
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def check_marketplace_member(marketplace_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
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
    def check_post_owner(post_id: int, user_id: int) -> bool:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .select("id")
            .eq("id", post_id)
            .eq("owner_id", user_id)
            .execute()
        )
        return len(response.data) > 0

    @staticmethod
    def get_sale_posts_with_orders(marketplace_id: int, user_id: int = None) -> List:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .select("*")
            .eq("marketplace_id", marketplace_id)
            .in_("status", ["active", "closed"])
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
    def get_orders_for_summary_generation(
        post_id: int, visibility: Optional[str] = None, user_id: int = None
    ) -> List:
        set_current_user_id(user_id)
        query = supabase.client.table("orders").select("*").eq("post_id", post_id)
        if visibility:
            query = query.eq("visibility", visibility)
        response = query.execute()
        return response.data

    @staticmethod
    def get_all_orders_for_summary(post_id: int, user_id: int = None) -> List:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("orders").select("*").eq("post_id", post_id).execute()
        )
        return response.data

    @staticmethod
    def get_summary_post_by_source(source_post_id: int, user_id: int = None):
        set_current_user_id(user_id)
        response = (
            supabase.client.table("summary_posts")
            .select("*")
            .eq("source_post_id", source_post_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_sale_posts_for_status(status: str, user_id: int = None) -> List:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .select("*")
            .eq("status", status)
            .execute()
        )
        return response.data

    @staticmethod
    def get_sale_posts_with_orders_by_marketplace(marketplace_id: int, user_id: int = None) -> List:
        set_current_user_id(user_id)
        response = (
            supabase.client.table("sale_posts")
            .select("*")
            .eq("marketplace_id", marketplace_id)
            .in_("status", ["active", "closed"])
            .execute()
        )
        return response.data

    @staticmethod
    def get_orders_by_marketplace(
        marketplace_id: int, status: Optional[str] = None, user_id: int = None
    ) -> List:
        set_current_user_id(user_id)
        query = (
            supabase.client.table("orders")
            .select("*")
            .eq("marketplace_id", marketplace_id)
        )
        if status:
            query = query.eq("status", status)
        response = query.execute()
        return response.data
