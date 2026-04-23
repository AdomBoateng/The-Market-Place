import uuid
from typing import Optional, List, Tuple
from src.config.settings import settings
import os


from src.database.session import supabase


class StorageService:
    def __init__(self):
        self.client = supabase.client
        self.bucket_name = settings.supabase_storage_bucket
        self.use_s3_compatible_mode = settings.use_s3_compatible_mode

        if self.use_s3_compatible_mode:
            try:
                import boto3

                self.s3_client = boto3.client(
                    "s3",
                    endpoint_url=settings.supabase_s3_endpoint_url,
                    aws_access_key_id=settings.supabase_service_key,
                    aws_secret_access_key=settings.supabase_service_key,
                    region_name="us-east-1",
                )
            except ImportError:
                raise ImportError(
                    "boto3 is required for S3-compatible mode. Install with: pip install boto3"
                )
        else:
            self.s3_client = None

    def upload_file(
        self, file_path: str, object_name: Optional[str] = None
    ) -> Optional[str]:
        if object_name is None:
            object_name = os.path.basename(file_path)

        try:
            if self.use_s3_compatible_mode:
                with open(file_path, "rb") as f:
                    self.s3_client.put_object(
                        Bucket=self.bucket_name, Key=object_name, Body=f
                    )
                return self._get_presigned_url(object_name)
            else:
                with open(file_path, "rb") as f:
                    self.client.storage.from_(self.bucket_name).upload(
                        file=f, path=object_name
                    )
                return self._get_presigned_url(object_name)
        except Exception as e:
            raise RuntimeError(f"Upload failed: {e}")

    def upload_bytes(
        self, file_bytes: bytes, object_name: str, content_type: str
    ) -> Optional[str]:
        try:
            if self.use_s3_compatible_mode:
                import io

                self.s3_client.put_object(
                    Bucket=self.bucket_name,
                    Key=object_name,
                    Body=io.BytesIO(file_bytes),
                    ContentType=content_type,
                )
                return self._get_presigned_url(object_name)
            else:
                self.client.storage.from_(self.bucket_name).upload(
                    file=file_bytes,
                    path=object_name,
                    file_options={"content-type": content_type},
                )
                return self._get_presigned_url(object_name)
        except Exception as e:
            raise RuntimeError(f"Upload failed: {e}")

    def delete_file(self, object_name: str) -> bool:
        try:
            if self.use_s3_compatible_mode:
                self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_name)
                return True
            else:
                self.client.storage.from_(self.bucket_name).remove([object_name])
                return True
        except Exception as e:
            raise RuntimeError(f"Delete failed: {e}")

    def _get_presigned_url(self, object_name: str, expires_in: int = 3600) -> str:
        try:
            if self.use_s3_compatible_mode:
                url = self.s3_client.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": self.bucket_name, "Key": object_name},
                    ExpiresIn=expires_in,
                )
                return url
            else:
                url = self.client.storage.from_(self.bucket_name).create_signed_url(
                    object_name, expires_in
                )
                return url
        except Exception as e:
            raise RuntimeError(f"Failed to generate URL: {e}")

    def get_file_url(self, object_name: str) -> str:
        try:
            if self.use_s3_compatible_mode:
                public_url = f"{settings.supabase_s3_endpoint_url}/{self.bucket_name}/{object_name}"
                return public_url
            else:
                url = self.client.storage.from_(self.bucket_name).get_public_url(
                    object_name
                )
                return url
        except Exception as e:
            raise RuntimeError(f"Failed to get URL: {e}")

    def validate_image(self, file) -> Tuple[bool, str]:
        content_type = getattr(file, "content_type", None)
        if content_type not in settings.allowed_image_types:
            return (
                False,
                f"Invalid file type. Allowed types: {settings.allowed_image_types}",
            )

        content = file.read()
        file.seek(0)

        if len(content) > settings.max_upload_size_mb * 1024 * 1024:
            return (
                False,
                f"File too large. Maximum size: {settings.max_upload_size_mb}MB",
            )

        return True, ""

    def upload_image(
        self, file, marketplace_id: int, post_id: Optional[int] = None
    ) -> str:
        content_type = file.content_type
        ext = content_type.split("/")[-1] if content_type else "jpg"
        object_name = f"marketplaces/{marketplace_id}/posts/{post_id or 'temp'}/{uuid.uuid4().hex}.{ext}"

        file_bytes = file.read()
        file.seek(0)

        self.upload_bytes(file_bytes, object_name, content_type)
        return self.get_file_url(object_name)


storage_service = StorageService()
