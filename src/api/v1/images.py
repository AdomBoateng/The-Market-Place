from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from src.database.session import supabase
from src.core.jwt import verify_token
import uuid

router = APIRouter(prefix="/images", tags=["Images"])
HTTP_401_UNAUTHORIZED = 401
HTTP_400_BAD_REQUEST = 400
HTTP_500_INTERNAL_SERVER_ERROR = 500


def get_current_user(token: str = None):
    if not token:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )

    try:
        payload = verify_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token payload"
            )

        result = (
            supabase.client.table("users")
            .select("id, full_name, email")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = result.data
        if not user:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        return {"id": user["id"]}
    except Exception as e:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail=str(e))


def get_storage_client():
    """Get Supabase storage client."""
    return supabase.client.storage


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    # Validate image
    valid_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in valid_types:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Invalid image type. Must be JPEG, PNG, GIF, or WebP",
        )
    
    # Check file size (5MB limit)
    file_bytes = await file.read()
    if len(file_bytes) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="File size exceeds 5MB limit",
        )

    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    object_name = f"users/{current_user['id']}/profile/{uuid.uuid4()}.{file_extension}"

    # Upload to Supabase Storage
    storage_client = get_storage_client()
    try:
        storage_client.from_("marketplace-images").upload(
            object_name, file_bytes
        )
        image_url = storage_client.from_("marketplace-images").get_public_url(object_name)
    except Exception as e:
        raise HTTPException(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}",
        )

    # Update user profile
    supabase.client.table("users").update({"profile_image_url": image_url}).eq(
        "id", current_user["id"]
    ).execute()

    return {"image_url": image_url, "message": "Image uploaded successfully"}


@router.delete("/delete/{object_name}")
async def delete_image(object_name: str, current_user=Depends(get_current_user)):
    storage_client = get_storage_client()
    try:
        storage_client.from_("marketplace-images").remove([object_name])
    except Exception as e:
        raise HTTPException(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete image: {str(e)}"
        )

    return {"message": "Image deleted successfully"}
