from typing import Optional
from src.database.session import supabase
from src.models.user import UserCreate, UserUpdate
from src.core.security import get_password_hash
 
 
async def get_user_by_email(email: str):
    response = await supabase.client.table("users").select("*").eq("email", email).execute()
    return response.data[0] if response.data else None
 
 
async def get_user_by_phone(phone_number: str):
    response = (
        await supabase.client.table("users")
        .select("*")
        .eq("phone_number", phone_number)
        .execute()
    )
    return response.data[0] if response.data else None
 
 
async def get_user_by_id(user_id: int):
    response = await supabase.client.table("users").select("*").eq("id", user_id).execute()
    return response.data[0] if response.data else None
 
 
async def get_user_by_identifier(identifier: str):
    response = (
        await supabase.client.table("users")
        .select("*")
        .or_(f"email.eq.{identifier},phone_number.eq.{identifier}")
        .execute()
    )
    return response.data[0] if response.data else None
 
 
async def create_user(user_data: UserCreate):
    password_hash = get_password_hash(user_data.password)
    user = {
        "full_name": user_data.full_name,
        "phone_number": user_data.phone_number,
        "email": user_data.email,
        "password_hash": password_hash,
        "status": "active",
    }
    response = await supabase.client.table("users").insert(user).execute()
    return response.data[0] if response.data else None
 
 
async def update_user(user_id: int, updates: UserUpdate):
    update_data = updates.model_dump(exclude_unset=True)
    response = (
        await supabase.client.table("users").update(update_data).eq("id", user_id).execute()
    )
    return response.data[0] if response.data else None
 
 
async def update_user_password(user_id: int, new_password_hash: str):
    response = (
        await supabase.client.table("users")
        .update({"password_hash": new_password_hash})
        .eq("id", user_id)
        .execute()
    )
    return response.data[0] if response.data else None
 
 
async def increment_phone_verification_count(user_id: int):
    response = (
        await supabase.client.table("users")
        .update({"phone_verified": True})
        .eq("id", user_id)
        .execute()
    )
    return response.data[0] if response.data else None
 
 
async def increment_email_verification_count(user_id: int):
    response = (
        await supabase.client.table("users")
        .update({"email_verified": True})
        .eq("id", user_id)
        .execute()
    )
    return response.data[0] if response.data else None

