from src.database.session import supabase
from typing import List, Optional


class SchedulerRepository:
    @staticmethod
    def get_pending_orders_for_timed_posts(current_time: str) -> List:
        response = (
            supabase.client.table("orders")
            .select("*, sale_posts:post_id(post_type, end_time)")
            .eq("sale_posts.post_type", "timed")
            .lt("sale_posts.end_time", current_time)
            .in_("status", ["pending", "confirmed"])
            .execute()
        )
        return response.data

    @staticmethod
    def get_closed_timed_posts(end_time: str) -> List:
        response = (
            supabase.client.table("sale_posts")
            .select("*")
            .eq("post_type", "timed")
            .eq("status", "active")
            .lt("end_time", end_time)
            .execute()
        )
        return response.data
