import secrets
from datetime import datetime, timedelta
from src.database.session import supabase
from src.core.security import verify_password, get_password_hash


def generate_verification_code(length: int = 6) -> str:
    return str(secrets.randbelow(10**length)).zfill(length)


def send_verification_code(phone_number: str, code: str) -> bool:
    try:
        supabase.table("audit_logs").insert(
            {
                "actor_type": "system",
                "action": "send_verification_code",
                "entity_type": "user",
                "metadata_json": {"phone_number": phone_number, "code_sent": True},
            }
        ).execute()
        return True
    except Exception:
        return False


def verify_code(phone_number: str, code: str) -> bool:
    result = (
        supabase.table("users")
        .select("phone_verification_code, phone_verification_expires_at")
        .eq("phone_number", phone_number)
        .single()
        .execute()
    )

    if not result.data:
        return False

    user_data = result.data
    if (
        user_data["phone_verification_expires_at"]
        and datetime.now() > user_data["phone_verification_expires_at"]
    ):
        return False

    return user_data["phone_verification_code"] == code


def update_user_profile(
    user_id: int,
    full_name: str = None,
    phone_number: str = None,
    verification_code: str = None,
    is_verification: bool = False,
):
    data = {}

    if is_verification and phone_number and verification_code:
        if not verify_code(phone_number, verification_code):
            return {"success": False, "error": "Invalid verification code"}

        data["phone_number"] = phone_number
        data["phone_verified"] = False
        data["new_phone_number"] = None
        data["phone_verification_code"] = None
        data["phone_verification_expires_at"] = None
    elif phone_number:
        data["new_phone_number"] = phone_number
        code = generate_verification_code()
        data["phone_verification_code"] = code
        data["phone_verification_expires_at"] = datetime.now() + timedelta(minutes=10)

        send_verification_code(phone_number, code)

    if full_name:
        data["full_name"] = full_name

    if data:
        supabase.table("users").update(data).eq("id", user_id).execute()
        return {
            "success": True,
            "message": "Profile updated successfully"
            if not is_verification
            else "Phone number verified successfully",
        }

    return {"success": False, "error": "No updates provided"}
