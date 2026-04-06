"""
Lop co so cua bo xu ly phan hoi va cac tien ich dung chung
"""

import asyncio
import time
from typing import Any, AsyncGenerator, Optional, AsyncIterable, List, TypeVar

from app.core.config import get_config
from app.core.logger import logger
from app.core.exceptions import StreamIdleTimeoutError
from app.services.grok.utils.download import DownloadService


T = TypeVar("T")


def _is_http2_error(e: Exception) -> bool:
    """Kiem tra xem co phai loi stream HTTP/2 hay khong"""
    err_str = str(e).lower()
    return "http/2" in err_str or "curl: (92)" in err_str or "stream" in err_str


def _normalize_line(line: Any) -> Optional[str]:
    """Chuan hoa dong phan hoi streaming, tuong thich voi tien to SSE data va dong trong"""
    if line is None:
        return None
    if isinstance(line, (bytes, bytearray)):
        text = line.decode("utf-8", errors="ignore")
    else:
        text = str(line)
    text = text.strip()
    if not text:
        return None
    if text.startswith("data:"):
        text = text[5:].strip()
    if text == "[DONE]":
        return None
    return text


def _collect_images(obj: Any) -> List[str]:
    """Thu thap de quy cac URL anh trong phan hoi"""
    urls: List[str] = []
    seen = set()

    def add(url: str):
        if not url or url in seen:
            return
        seen.add(url)
        urls.append(url)

    def walk(value: Any):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in {"generatedImageUrls", "imageUrls", "imageURLs"}:
                    if isinstance(item, list):
                        for url in item:
                            if isinstance(url, str):
                                add(url)
                    elif isinstance(item, str):
                        add(item)
                    continue
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(obj)
    return urls


async def _with_idle_timeout(
    iterable: AsyncIterable[T],
    idle_timeout: float,
    model: str = "",
    first_item_timeout: Optional[float] = None,
) -> AsyncGenerator[T, None]:
    """
    Bao goi bo lap bat dong bo va bo sung kiem tra timeout khi nhan roi

    Args:
        iterable: Bo lap bat dong bo goc
        idle_timeout: Thoi gian timeout khi nhan roi (giay), 0 co nghia la tat
        model: Ten mo hinh (dung cho log)
    """
    try:
        idle_timeout = float(idle_timeout or 0)
    except (ValueError, TypeError):
        idle_timeout = 0.0

    try:
        first_item_timeout = float(first_item_timeout or 0) if first_item_timeout is not None else 0.0
    except (ValueError, TypeError):
        first_item_timeout = 0.0

    if idle_timeout <= 0:
        async for item in iterable:
            yield item
        return

    iterator = iterable.__aiter__()

    async def _maybe_aclose(it):
        aclose = getattr(it, "aclose", None)
        if not aclose:
            return
        try:
            await aclose()
        except Exception:
            pass

    got_first_item = False
    while True:
        try:
            current_timeout = idle_timeout
            if (not got_first_item) and first_item_timeout and first_item_timeout > 0:
                current_timeout = first_item_timeout
            item = await asyncio.wait_for(iterator.__anext__(), timeout=current_timeout)
            got_first_item = True
            yield item
        except asyncio.TimeoutError:
            logger.warning(
                f"Stream idle timeout after {current_timeout}s",
                extra={
                    "model": model,
                    "idle_timeout": current_timeout,
                    "first_item_timeout": first_item_timeout,
                    "got_first_item": got_first_item,
                },
            )
            await _maybe_aclose(iterator)
            raise StreamIdleTimeoutError(current_timeout)
        except asyncio.CancelledError:
            await _maybe_aclose(iterator)
            raise
        except StopAsyncIteration:
            break


class BaseProcessor:
    """Bo xu ly co so"""

    def __init__(self, model: str, token: str = ""):
        self.model = model
        self.token = token
        self.created = int(time.time())
        self.app_url = get_config("app.app_url")
        self._dl_service: Optional[DownloadService] = None

    def _get_dl(self) -> DownloadService:
        """Lay thuc the dich vu tai xuong (tai su dung)"""
        if self._dl_service is None:
            self._dl_service = DownloadService()
        return self._dl_service

    async def close(self):
        """Giai phong tai nguyen cua dich vu tai xuong"""
        if self._dl_service:
            await self._dl_service.close()
            self._dl_service = None

    async def process_url(self, path: str, media_type: str = "image") -> str:
        """Xu ly URL tai san"""
        dl_service = self._get_dl()
        return await dl_service.resolve_url(path, self.token, media_type)


__all__ = [
    "BaseProcessor",
    "_with_idle_timeout",
    "_normalize_line",
    "_collect_images",
    "_is_http2_error",
]
