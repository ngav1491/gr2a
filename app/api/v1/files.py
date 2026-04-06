"""
Router API dich vu tep
"""

import aiofiles.os
from urllib.parse import unquote
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.logger import logger
from app.core.storage import DATA_DIR

router = APIRouter(tags=["Files"])

# Thu muc goc cua bo dem
BASE_DIR = DATA_DIR / "tmp"
IMAGE_DIR = BASE_DIR / "image"
VIDEO_DIR = BASE_DIR / "video"


def _normalize_cached_filename(filename: str) -> str:
    """
    Chuan hoa ten tep do client truyen vao, tuong thich ca truong hop cuoi chuoi bi dinh kem dau gach cheo nguoc.
    """
    value = (filename or "").strip()
    # Thu giai ma mot lan de tuong thich cac ma hoa nhu %5C
    try:
        value = unquote(value)
    except Exception:
        pass
    value = value.strip().strip('"').strip("'").rstrip("\\/")
    # Lam phang ky tu phan cach duong dan theo quy tac dat ten cache
    value = value.replace("\\", "-").replace("/", "-")
    return value


@router.get("/image/{filename:path}")
async def get_image(filename: str):
    """
    Lay tep anh
    """
    filename = _normalize_cached_filename(filename)

    file_path = IMAGE_DIR / filename

    if await aiofiles.os.path.exists(file_path):
        if await aiofiles.os.path.isfile(file_path):
            content_type = "image/jpeg"
            if file_path.suffix.lower() == ".png":
                content_type = "image/png"
            elif file_path.suffix.lower() == ".webp":
                content_type = "image/webp"

            # Bo sung header cache de ho tro browser/CDN cache trong tinh huong dong thoi cao
            return FileResponse(
                file_path,
                media_type=content_type,
                headers={"Cache-Control": "public, max-age=31536000, immutable"},
            )

    logger.warning(f"Image not found: {filename}")
    raise HTTPException(status_code=404, detail="Image not found")


@router.get("/video/{filename:path}")
async def get_video(filename: str):
    """
    Lay tep video
    """
    filename = _normalize_cached_filename(filename)

    file_path = VIDEO_DIR / filename

    if await aiofiles.os.path.exists(file_path):
        if await aiofiles.os.path.isfile(file_path):
            return FileResponse(
                file_path,
                media_type="video/mp4",
                headers={"Cache-Control": "public, max-age=31536000, immutable"},
            )

    logger.warning(f"Video not found: {filename}")
    raise HTTPException(status_code=404, detail="Video not found")
