from fastapi import APIRouter, HTTPException, Body, Depends, status
from src.services.profile_service import update_user_profile
from src.database.session import supabase
from src.core.jwt import verify_token
from datetime import datetime

router = APIRouter(prefix="/profiles", tags=["Profiles"])

HTTP_401_UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED
HTTP_400_BAD_REQUEST = status.HTTP_400_BAD_REQUEST


def get_current_user(token: str = None):
    if not token:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )

    try:
        payload = verify_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token payload"
            )

        from src.models.user import User

        result = (
            supabase.client.table("users")
            .select("id, phone_verified, phone_number, new_phone_number")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = result.data
        if not user:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        return {
            "id": user["id"],
            "phone_verified": user["phone_verified"],
            "phone_number": user["phone_number"],
            "new_phone_number": user["new_phone_number"],
        }
    except Exception as e:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail=str(e))


@router.patch("/update")
async def update_profile(
    profile_data: dict = Body(...),
    current_user=Depends(get_current_user),
):
    user_id = current_user["id"]
    has_verified_phone = current_user["phone_verified"]
    pending_phone = current_user.get("new_phone_number")

    phone_changed = profile_data.get(
        "phone_number"
    ) and pending_phone != profile_data.get("phone_number")

    if not has_verified_phone and pending_phone:
        if phone_changed:
            result = update_user_profile(
                user_id,
                full_name=profile_data.get("full_name"),
                phone_number=profile_data.get("phone_number"),
            )
        else:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="Please verify your current phone number first",
            )
    else:
        result = update_user_profile(
            user_id,
            full_name=profile_data.get("full_name"),
            phone_number=profile_data.get("phone_number"),
        )

    if not result["success"]:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail=result.get("error", "Failed to update profile"),
        )

    return result


@router.post("/verify-phone")
async def verify_phone(
    code: str = Body(..., embed=True),
    current_user=Depends(get_current_user),
):
    phone_to_verify = (
        current_user.get("new_phone_number") or current_user["phone_number"]
    )

    if not phone_to_verify:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="No phone number pending verification",
        )

    result = update_user_profile(
        user_id=current_user["id"],
        phone_number=phone_to_verify,
        verification_code=code,
        is_verification=True,
    )

    if not result["success"]:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail=result.get("error", "Verification failed"),
        )

    return result
