"""
Photo upload service stub for MVP.

For MVP, accept photo URLs directly (e.g. from Expo ImagePicker uploaded to Cloudinary).
In production, add S3 presigned URL flow or direct upload.
"""

import logging
import uuid

logger = logging.getLogger(__name__)


class PhotoService:
    @staticmethod
    def generate_upload_url(file_extension: str = "jpg") -> dict:
        """Generate a presigned upload URL. Stubbed for MVP."""
        # In production: generate S3 presigned URL
        fake_key = f"uploads/{uuid.uuid4()}.{file_extension}"
        return {
            "upload_url": f"https://s3.amazonaws.com/lineskip-uploads/{fake_key}",
            "file_key": fake_key,
            "public_url": f"https://lineskip-uploads.s3.amazonaws.com/{fake_key}",
        }

    @staticmethod
    def validate_photo_url(url: str) -> bool:
        """Basic validation that a URL looks like an image URL."""
        if not url:
            return False
        return url.startswith("http") and any(
            ext in url.lower() for ext in [".jpg", ".jpeg", ".png", ".webp", ".heic"]
        )
