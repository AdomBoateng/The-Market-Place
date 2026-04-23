from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from src.services.s3_service import storage_service
from src.database.session import supabase
from src.core.jwt import verify_token
import uuid

router = APIRouter(prefix="/images", tags=["Images"])
HTTP_401_UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED
HTTP_400_BAD_REQUEST = status.HTTP_400_BAD_REQUEST
HTTP_500_INTERNAL_SERVER_ERROR = status.HTTP_500_INTERNAL_SERVER_ERROR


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


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    is_valid, error_message = s3_service.validate_image(file)

    if not is_valid:
        raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=error_message)

    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    object_name = f"users/{current_user['id']}/profile/{uuid.uuid4()}.{file_extension}"

    file_bytes = await file.read()
    image_url = s3_service.upload_bytes(file_bytes, object_name, file.content_type)

    supabase.client.table("users").update({"profile_image_url": image_url}).eq(
        "id", current_user["id"]
    ).execute()

    return {"image_url": image_url, "message": "Image uploaded successfully"}


@router.delete("/delete/{object_name}")
async def delete_image(object_name: str, current_user=Depends(get_current_user)):
    if not s3_service.delete_file(object_name):
        raise HTTPException(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete image"
        )

    return {"message": "Image deleted successfully"}
