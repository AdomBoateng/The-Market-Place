from src.database.session import supabase


def set_current_user_id(user_id: int) -> None:
    """Set RLS context to enable row-level security filtering."""
    if supabase.client:
        supabase.client.rpc(
            "set", {"name": "app.current_user_id", "value": str(user_id)}
        ).execute()
