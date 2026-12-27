import os
import uuid
from io import BytesIO
from pathlib import Path
from flask import current_app
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_MIMES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov"}
ALLOWED_VIDEO_MIMES = {"video/mp4", "video/webm", "video/quicktime"}


class UploadError(ValueError):
    pass


def save_uploaded_media(file_storage, folder: str, owner_id: str, allow_video: bool = False) -> dict:
    if not file_storage or not file_storage.filename:
        raise UploadError("No file provided.")

    safe_orig = secure_filename(file_storage.filename)
    ext = Path(safe_orig).suffix.lower()
    mime = (file_storage.mimetype or "").lower()

    is_image = ext in ALLOWED_IMAGE_EXTENSIONS and mime in ALLOWED_IMAGE_MIMES
    is_video = allow_video and ext in ALLOWED_VIDEO_EXTENSIONS and mime in ALLOWED_VIDEO_MIMES

    if not is_image and not is_video:
        allowed_msg = "JPG, PNG, WEBP images" + (" or MP4/WEBM videos" if allow_video else "")
        raise UploadError(f"Unsupported file type. Allowed: {allowed_msg}.")

    raw = file_storage.read()
    if not raw:
        raise UploadError("Uploaded file is empty.")

    max_mb = current_app.config["MAX_VIDEO_SIZE_MB"] if is_video else current_app.config["MAX_IMAGE_SIZE_MB"]
    if len(raw) > max_mb * 1024 * 1024:
        raise UploadError(f"File is too large. Maximum allowed size is {max_mb} MB.")

    # Verify image content integrity with Pillow (blocks disguised scripts/corrupt files)
    if is_image:
        try:
            with Image.open(BytesIO(raw)) as img:
                img.verify()
        except (UnidentifiedImageError, OSError):
            raise UploadError("Uploaded file is not a valid image.")

    filename = f"{uuid.uuid4().hex}{ext}"
    relative_path = f"{folder}/{owner_id}/{filename}".replace("\\", "/")

    # Local disk storage
    upload_root = Path(current_app.config["UPLOAD_FOLDER"])
    dest = (upload_root / relative_path).resolve()
    if not str(dest).startswith(str(upload_root.resolve())):
        raise UploadError("Invalid storage destination.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "wb") as f:
        f.write(raw)

    return {
        "storage_path": relative_path,
        "url": f"/uploads/{relative_path}",
        "file_name": safe_orig[:180] or filename,
        "mime_type": mime,
        "file_size_bytes": len(raw),
        "media_type": "video" if is_video else "image",
    }


def delete_local_media(storage_path: str | None) -> None:
    if not storage_path:
        return
    upload_root = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    target = (upload_root / storage_path).resolve()
    if str(target).startswith(str(upload_root)) and target.exists() and target.is_file():
        try:
            os.remove(target)
        except OSError:
            pass
