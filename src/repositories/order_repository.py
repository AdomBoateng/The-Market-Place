from src.database.session import supabase
from typing import List, Optional, Tuple


class OrderRepository:
    @staticmethod
    def get_order_by_id(order_id: int):
        response = (
            supabase.client.table("orders").select("*").eq("id", order_id).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_order_with_details(order_id: int):
        response = (
            supabase.client.table("orders")
            .select("*, users:buyer_id(full_name)")
            .eq("id", order_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_orders_by_post(post_id: int, visibility: Optional[str] = None) -> List:
        query = supabase.client.table("orders").select("*").eq("post_id", post_id)
        if visibility:
            query = query.eq("visibility", visibility)
        response = query.execute()
        return response.data

    @staticmethod
    def get_orders_with_buyer_info(post_id: int) -> List:
        response = (
            supabase.client.table("orders")
            .select("*, users:buyer_id(full_name)")
            .eq("post_id", post_id)
            .execute()
        )
        return response.data

    @staticmethod
    def get_orders_for_buyer(post_id: int, buyer_id: int) -> List:
        response = (
            supabase.client.table("orders")
            .select("*")
            .eq("post_id", post_id)
            .eq("buyer_id", buyer_id)
            .execute()
        )
        return response.data

    @staticmethod
    def create_order(
        marketplace_id: int,
        post_id: int,
        buyer_id: int,
        order_text: str,
        visibility: str,
        status: str = "pending",
    ):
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
    def update_order_status(order_id: int, status: str):
        response = (
            supabase.client.table("orders")
            .update({"status": status})
            .eq("id", order_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def update_order(order_id: int, **kwargs):
        response = (
            supabase.client.table("orders").update(kwargs).eq("id", order_id).execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def get_orders_by_marketplace(
        marketplace_id: int, status: Optional[str] = None
    ) -> List:
        query = (
            supabase.client.table("orders")
            .select("*")
            .eq("marketplace_id", marketplace_id)
        )
        if status:
            query = query.eq("status", status)
        response = query.execute()
        return response.data

    @staticmethod
    def get_orders_by_user(user_id: int) -> List:
        response = (
            supabase.client.table("orders")
            .select("*")
            .eq("buyer_id", user_id)
            .execute()
        )
        return response.data

    @staticmethod
    def get_orders_by_post_and_buyer(post_id: int, buyer_id: int):
        response = (
            supabase.client.table("orders")
            .select("*")
            .eq("post_id", post_id)
            .eq("buyer_id", buyer_id)
            .execute()
        )
        return response.data[0] if response.data else None

    @staticmethod
    def check_order_owner(order_id: int, user_id: int) -> bool:
        response = (
            supabase.client.table("orders")
            .select("id, buyer_id, post_id")
            .eq("id", order_id)
            .execute()
        )
        if not response.data:
            return False
        order = response.data[0]
        post_response = (
            supabase.client.table("sale_posts")
            .select("owner_id")
            .eq("id", order["post_id"])
            .execute()
        )
        if not post_response.data:
            return False
        return (
            order["buyer_id"] == user_id or post_response.data[0]["owner_id"] == user_id
        )

    @staticmethod
    def check_order_buyer(order_id: int, user_id: int) -> bool:
        response = (
            supabase.client.table("orders")
            .select("id, buyer_id")
            .eq("id", order_id)
            .execute()
        )
        return response.data and response.data[0]["buyer_id"] == user_id

    @staticmethod
    def count_orders_by_marketplace(marketplace_id: int) -> int:
        response = (
            supabase.client.table("orders")
            .select("id", count="exact")
            .eq("marketplace_id", marketplace_id)
            .execute()
        )
        return response.count or 0

    @staticmethod
    def count_orders_by_status(marketplace_id: int, status: str) -> int:
        response = (
            supabase.client.table("orders")
            .select("id", count="exact")
            .eq("marketplace_id", marketplace_id)
            .eq("status", status)
            .execute()
        )
        return response.count or 0

    @staticmethod
    def get_orders_by_marketplace_and_status(marketplace_id: int, status: str) -> List:
        response = (
            supabase.client.table("orders")
            .select("*")
            .eq("marketplace_id", marketplace_id)
            .eq("status", status)
            .execute()
        )
        return response.data

    @staticmethod
    def create_summary_post(
        marketplace_id: int,
        source_post_id: int,
        summary_content_public: str,
        summary_content_owner: str,
        closure_type: str,
    ):
        summary = {
            "marketplace_id": marketplace_id,
            "source_post_id": source_post_id,
            "summary_content_public": summary_content_public,
            "summary_content_owner": summary_content_owner,
            "closure_type": closure_type,
        }
        response = supabase.client.table("summary_posts").insert(summary).execute()
        return response.data[0] if response.data else None

    @staticmethod
    def get_all_orders_for_admin(
        status: Optional[str] = None, limit: int = 100, offset: int = 0
    ) -> Tuple[List, int]:
        query = (
            supabase.client.table("orders")
            .select("*", count="exact")
            .select("""
            *, 
            marketplaces:name(marketplace_id, name),
            sale_posts:title(post_id, title),
            users:buyer_id(full_name)
        """)
        )

        if status:
            query = query.eq("status", status)

        response = query.range(offset, offset + limit - 1).execute()
        return response.data, response.count or 0

    @staticmethod
    def get_all_orders_for_admin(
        status: Optional[str] = None, limit: int = 100, offset: int = 0
    ) -> Tuple[List, int]:
        query = (
            supabase.client.table("orders")
            .select("*", count="exact")
            .select("""
            *, 
            marketplaces:name(marketplace_id, name),
            sale_posts:title(post_id, title),
            users:buyer_id(full_name)
        """)
        )

        if status:
            query = query.eq("status", status)

        response = query.range(offset, offset + limit - 1).execute()
        return response.data, response.count or 0

    @staticmethod
    def get_summary_post_by_source(source_post_id: int):
        response = (
            supabase.client.table("summary_posts")
            .select("*")
            .eq("source_post_id", source_post_id)
            .execute()
        )
        return response.data[0] if response.data else None
