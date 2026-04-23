from pydantic import BaseModel
from typing import Optional, List


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    profile_image_url: Optional[str] = None


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None


class ProfileImageUploadResponse(BaseModel):
    image_url: str
    message: str = "Image uploaded successfully"


class ProfileUpdateResponse(BaseModel):
    success: bool
    message: str
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    profile_image_url: Optional[str] = None
