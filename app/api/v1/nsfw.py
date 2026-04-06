"""
Router API quy trinh NSFW day du
"""

import re
import asyncio
import math
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.core.config import get_config
from app.core.exceptions import AppException, ErrorType, ValidationException
from app.core.logger import logger
from app.services.grok.services.image import ImageGenerationService
from app.services.grok.services.model import ModelService
from app.services.grok.services.video import VideoService, VideoCollectProcessor
from app.services.token import get_token_manager


router = APIRouter(tags=["NSFW"])

RATIO_TO_SIZE = {
    "16:9": "1280x720",
    "9:16": "720x1280",
    "3:2": "1792x1024",
    "2:3": "1024x1792",
    "1:1": "1024x1024",
}


def _tool_error_response(exc: AppException) -> JSONResponse:
    """Tra ve loi nghiep vu voi ma 200 de tranh lop cong cu chi nhin thay ma HTTP."""
    logger.warning(
        "NSFW API business error: "
        f"type={exc.error_type}, code={exc.code}, param={exc.param}, message={exc.message}"
    )
    return JSONResponse(
        status_code=200,
        content={
            "success": False,
            "result": exc.message,
            "error": {
                "message": exc.message,
                "type": exc.error_type,
                "param": exc.param,
                "code": exc.code,
            },
        },
    )

class NSFWRequest(BaseModel):
    """Yeu cau NSFW day du"""

    image_prompt: str = Field(..., description="Prompt anh")
    video_prompt: Optional[str] = Field(None, description="Prompt video (tuy chon)")
    aspect_ratio: Optional[str] = Field(
        None, description="Ti le: 16:9/9:16/3:2/2:3/1:1"
    )
    ratio: Optional[str] = Field(
        None, description="Bi danh ti le: 16:9/9:16/3:2/2:3/1:1"
    )
    size: Optional[str] = Field(
        None,
        description="Bi danh kich thuoc: 1280x720/720x1280/1792x1024/1024x1792/1024x1024",
    )
    image_parallel: int = Field(4, ge=1, le=8, description="So luong tao anh dong thoi")
    video_parallel: int = Field(4, ge=1, le=8, description="So luong video dong thoi")
    max_image_attempts: int = Field(20, ge=1, le=50, description="So lan thu tao anh toi da")
    video_length: int = Field(6, ge=5, le=15, description="So giay video")
    resolution: str = Field("480p", description="Do phan giai video: 480p/720p")
    preset: str = Field("spicy", description="Phong cach video: fun/normal/spicy")
    pro: bool = Field(False, description="Che do chat luong")
    upscale: bool = Field(True, description="Co thu nang cap do phan giai sau khi video hoan tat hay khong")
    image_only: bool = Field(False, description="Chi tao anh, khong tao video")
    parent_post_only: bool = Field(
        True, description="Chi su dung duong dan `parentPostId`, khong lui ve duong dan tai len anh"
    )
    text_video_fallback: bool = Field(
        True, description="Khi `parentPostId` tra ve ket qua rong, lui ve tao video bang prompt van ban thong thuong"
    )
    parent_post_empty_retry: int = Field(
        3, ge=1, le=10, description="So lan retry khi `parentPostId` tra ve ket qua rong"
    )
    parent_post_empty_retry_delay: float = Field(
        2.0, ge=0.0, le=30.0, description="Khoang cach retry khi `parentPostId` tra ve ket qua rong (giay)"
    )


def _normalize_ratio(raw: str) -> str:
    ratio = (raw or "").strip()
    ratio = ratio.replace("：", ":").replace("/", ":").replace(" ", "")
    # Tuong thich truong hop go nham 16x9 thanh dinh dang ti le
    m = re.match(r"^(\d+)[xX](\d+)$", ratio)
    if m:
        ratio = f"{m.group(1)}:{m.group(2)}"
    if ratio not in RATIO_TO_SIZE:
        raise ValidationException(
            message="aspect_ratio must be one of 16:9/9:16/3:2/2:3/1:1",
            param="aspect_ratio",
            code="invalid_aspect_ratio",
        )
    return ratio


def _resolve_ratio(data: NSFWRequest) -> str:
    """Tuong thich ba cach nhap `aspect_ratio` / `ratio` / `size`."""
    raw_ratio = (data.aspect_ratio or "").strip() or (data.ratio or "").strip()
    raw_ratio = raw_ratio.replace("：", ":").replace("/", ":")
    if not raw_ratio:
        # Tuong thich truong hop truyen `size` truc tiep thanh chuoi ti le (vi du 16:9)
        maybe_ratio_in_size = (data.size or "").strip()
        maybe_ratio_in_size = maybe_ratio_in_size.replace("：", ":").replace("/", ":")
        if ":" in maybe_ratio_in_size:
            raw_ratio = maybe_ratio_in_size
    if raw_ratio:
        return _normalize_ratio(raw_ratio)

    raw_size = (data.size or "").strip()
    raw_size = raw_size.replace("：", ":").replace("*", "x")
    if raw_size:
        # Truoc tien anh xa chinh xac cac kich thuoc pho bien
        for ratio, size in RATIO_TO_SIZE.items():
            if size == raw_size:
                return ratio

        # Sau do tuong thich moi kich thuoc WxH bat ky (vi du 1536x864)
        m = re.match(r"^\s*(\d+)\s*[xX]\s*(\d+)\s*$", raw_size)
        if m:
            w = int(m.group(1))
            h = int(m.group(2))
            if w > 0 and h > 0:
                v = w / h
                candidates = {
                    "16:9": 16 / 9,
                    "9:16": 9 / 16,
                    "3:2": 3 / 2,
                    "2:3": 2 / 3,
                    "1:1": 1.0,
                }
                # Chon ti le hop le gan nhat
                return min(candidates.keys(), key=lambda k: math.fabs(candidates[k] - v))

    return "2:3"


def _normalize_image_url(url: str) -> str:
    app_url = (get_config("app.app_url") or "").strip().rstrip("/")
    if url.startswith("http://") or url.startswith("https://"):
        return url
    if not url.startswith("/"):
        url = f"/{url}"
    if app_url:
        return f"{app_url}{url}"
    return url


def _extract_video_urls(content: str) -> tuple[str, str]:
    if not content:
        return "", ""
    src_match = re.search(r'<source[^>]+src="([^"]+)"', content, re.IGNORECASE)
    poster_match = re.search(r'poster="([^"]+)"', content, re.IGNORECASE)
    video_url = src_match.group(1) if src_match else ""
    poster_url = poster_match.group(1) if poster_match else ""
    if (not video_url) and content.startswith(("http://", "https://")):
        video_url = content.strip()
    return video_url, poster_url


def _clean_url(url: str) -> str:
    """Lam sach ky tu rac o cuoi URL de tranh client gui nham request."""
    value = (url or "").strip().strip('"').strip("'")
    value = value.rstrip("\\")
    return value


def _extract_parent_post_id(image_url: str) -> str:
    """Trich xuat gia tri `parentPostId` ung vien tu URL anh cuc bo."""
    if not image_url:
        return ""
    # Vi du: /v1/files/image/<uuid>-final.jpg
    m = re.search(
        r"/v1/files/image/([0-9a-fA-F-]{32,36})(?:-[a-z]+)?\.(?:jpg|jpeg|png|webp)$",
        image_url,
    )
    if m:
        return m.group(1)
    # Phuong an du phong: uuid o vi tri bat ky
    m = re.search(r"([0-9a-fA-F-]{32,36})", image_url)
    if m:
        return m.group(1)
    return ""


def _build_imagine_public_url(parent_post_id: str) -> str:
    """Tao URL anh imagine-public dua tren `image_id` / `parentPostId`."""
    if not parent_post_id:
        return ""
    return f"https://imagine-public.x.ai/imagine-public/images/{parent_post_id}.jpg"


def _token_tag(token: str) -> str:
    raw = token[4:] if token.startswith("sso=") else token
    if not raw:
        return "empty"
    if len(raw) <= 14:
        return raw
    return f"{raw[:6]}...{raw[-6:]}"


async def _pick_image_token() -> tuple[Any, str]:
    token_mgr = await get_token_manager()
    await token_mgr.reload_if_stale()
    token = None
    for pool_name in ModelService.pool_candidates_for_model("grok-imagine-1.0"):
        token = token_mgr.get_token(pool_name)
        if token:
            break
    if not token:
        raise AppException(
            message="No available tokens. Please try again later.",
            error_type=ErrorType.RATE_LIMIT.value,
            code="rate_limit_exceeded",
            status_code=429,
        )
    return token_mgr, token


async def _generate_nsfw_inner(data: NSFWRequest) -> Dict[str, Any]:
    """
    Quy trinh NSFW day du:
    1) Tao anh dong thoi (toi da `max_image_attempts` vong)
    2) Chon anh dau tien de tao video (co the tat)
    3) Tra ve URL cuc bo va van ban tong hop
    """
    if not data.image_prompt or not data.image_prompt.strip():
        raise ValidationException(
            message="image_prompt cannot be empty",
            param="image_prompt",
            code="empty_image_prompt",
        )

    ratio = _resolve_ratio(data)
    image_prompt = data.image_prompt.strip()
    raw_video_prompt = (data.video_prompt or "").strip()
    video_prompt_is_custom = VideoService.is_meaningful_video_prompt(raw_video_prompt)
    video_prompt = raw_video_prompt if video_prompt_is_custom else ""
    fields_set = set(getattr(data, "model_fields_set", set()))
    effective_resolution = data.resolution
    effective_video_length = data.video_length

    logger.info(
        f"NSFW start: ratio={ratio}, image_parallel={data.image_parallel}, "
        f"max_image_attempts={data.max_image_attempts}, image_only={data.image_only}, "
        f"parent_post_only={data.parent_post_only}, "
        f"text_video_fallback={data.text_video_fallback}, "
        f"parent_post_empty_retry={data.parent_post_empty_retry}, "
        f"parent_post_empty_retry_delay={data.parent_post_empty_retry_delay}"
    )
    logger.info(
        f"NSFW ratio input: aspect_ratio={data.aspect_ratio}, ratio={data.ratio}, size={data.size}"
    )
    logger.info(f"NSFW image prompt: {image_prompt[:120]}")
    logger.info(f"NSFW video prompt: {video_prompt[:120]}")
    logger.info(
        "NSFW video config: "
        f"resolution={effective_resolution}, video_length={effective_video_length}, "
        f"upscale={data.upscale}, fields_set={sorted(fields_set)}"
    )
    if raw_video_prompt and not video_prompt_is_custom:
        logger.info(
            "NSFW video prompt treated as generic, force spicy mode with image-url-only message"
        )
    if not video_prompt_is_custom:
        logger.info(
            "NSFW video prompt absent or generic, force spicy mode with image-url-only message"
        )

    token_mgr, token = await _pick_image_token()
    model_info = ModelService.get("grok-imagine-1.0")
    if not model_info:
        raise AppException(
            message="Model grok-imagine-1.0 not found",
            error_type=ErrorType.SERVER.value,
            code="model_not_found",
            status_code=500,
        )

    image_service = ImageGenerationService()
    images: List[str] = []
    seen = set()

    async def _generate_one() -> Optional[str]:
        result = await image_service.generate(
            token_mgr=token_mgr,
            token=token,
            model_info=model_info,
            prompt=image_prompt,
            n=1,
            response_format="url",
            size=RATIO_TO_SIZE[ratio],
            aspect_ratio=ratio,
            stream=False,
            enable_nsfw=True,
            enable_pro=data.pro,
        )
        if isinstance(result.data, list) and result.data:
            first = result.data[0]
            if first and first != "error":
                return _normalize_image_url(first)
        return None

    for attempt in range(1, data.max_image_attempts + 1):
        remain = max(1, data.image_parallel - len(images))
        tasks = [_generate_one() for _ in range(remain)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        new_count = 0
        for item in results:
            if isinstance(item, Exception):
                logger.warning(f"NSFW image attempt failed: {item}")
                continue
            if item and item not in seen:
                seen.add(item)
                images.append(item)
                new_count += 1
        logger.info(
            f"NSFW image attempt {attempt}/{data.max_image_attempts}: +{new_count}, total={len(images)}"
        )
        if len(images) >= data.image_parallel:
            break

    if not images:
        raise AppException(
            message="NSFW image generation failed after retries",
            error_type=ErrorType.SERVER.value,
            code="nsfw_image_failed",
            status_code=502,
        )

    response_payload: Dict[str, Any] = {
        "image_prompt": image_prompt,
        "video_prompt": video_prompt,
        "aspect_ratio": ratio,
        "images": images,
        "videos": [],
    }

    if data.image_only:
        lines = [
            f"Prompt anh: {image_prompt}",
            f"Tỷ lệ: {ratio}",
            "Liên kết trả về:",
        ]
        for idx, u in enumerate(images, 1):
            lines.append(f"{idx}. {u}")
        text = "\n".join(lines)
        response_payload["result"] = text
        return response_payload

    sem = asyncio.Semaphore(max(1, data.video_parallel))

    # Phân bổ trước các token khác nhau cho các tác vụ video chạy song song để tránh tranh chấp cùng một token.
    video_pool_candidates = ModelService.pool_candidates_for_model("grok-imagine-1.0-video")
    used_video_tokens: set[str] = set()
    video_task_tokens: list[str] = []
    for idx in range(len(images)):
        token_info = token_mgr.get_token_for_video(
            resolution=effective_resolution,
            video_length=effective_video_length,
            pool_candidates=video_pool_candidates,
            exclude=used_video_tokens,
        )
        if not token_info:
            raise AppException(
                message=(
                    "No enough distinct tokens for parallel video generation. "
                    "Please reduce video_parallel or add more tokens."
                ),
                error_type=ErrorType.RATE_LIMIT.value,
                code="insufficient_distinct_video_tokens",
                status_code=429,
            )
        task_token = token_info.token[4:] if token_info.token.startswith("sso=") else token_info.token
        used_video_tokens.add(task_token)
        video_task_tokens.append(task_token)
        pool_name = token_mgr.get_pool_name_for_token(task_token) or "unknown"
        logger.info(
            f"NSFW video token assigned: task={idx + 1}, pool={pool_name}, token={_token_tag(task_token)}"
        )

    async def _gen_video(image_url: str, index: int, task_token: str) -> Dict[str, Any]:
        async with sem:
            task_tag = f"task={index}, token={_token_tag(task_token)}"
            logger.info(f"NSFW video start: {task_tag}, image={image_url[:120]}")
            parent_post_id = _extract_parent_post_id(image_url)
            # Đồng bộ với quy tắc hiện tại:
            # - Có prompt video: mode=custom
            # - Không có prompt video: mode=extremely-spicy-or-crazy
            # Tại đây giữ `task_preset` chỉ để tương thích luồng gọi cũ, không còn dùng làm căn cứ quyết định mode cuối cùng.
            task_mode = "custom" if video_prompt_is_custom else "extremely-spicy-or-crazy"
            task_preset = "custom" if video_prompt_is_custom else "spicy"
            task_prompt = video_prompt if video_prompt_is_custom else ""
            logger.info(
                "NSFW video mode resolved: "
                f"{task_tag}, mode={task_mode}, "
                f"video_prompt_custom={video_prompt_is_custom}, "
                f"video_prompt_raw_provided={bool(raw_video_prompt)}"
            )
            try:
                raw_video_response: Dict[str, Any] = {}
                video_content = ""
                video_url = ""
                poster_url = ""

                # Ưu tiên tạo video trực tiếp bằng `parentPostId` để tránh tải lên ảnh bổ sung.
                used_parent_post = False
                if parent_post_id:
                    source_image_url = _build_imagine_public_url(parent_post_id)
                    logger.info(
                        "NSFW video parentPostId path: "
                        f"{task_tag}, parent_post_id={parent_post_id}, source_image_url={source_image_url}"
                    )
                    used_parent_post = True
                    for p_attempt in range(1, data.parent_post_empty_retry + 1):
                        response_stream = await VideoService().generate_from_parent_post(
                            token=task_token,
                            prompt=task_prompt,
                            parent_post_id=parent_post_id,
                            source_image_url=source_image_url,
                            aspect_ratio=ratio,
                            video_length=effective_video_length,
                            resolution=effective_resolution,
                            preset=task_preset,
                        )
                        processor = VideoCollectProcessor(
                            "grok-imagine-1.0-video",
                            task_token,
                            upscale_on_finish=data.upscale,
                        )
                        raw_video_response = await processor.process(response_stream)
                        video_content = (
                            raw_video_response.get("choices", [{}])[0]
                            .get("message", {})
                            .get("content", "")
                        )
                        # [MỚI] Ưu tiên trích xuất `post_id` từ kết quả trả về hoặc bộ xử lý
                        task_post_id = raw_video_response.get("post_id") or getattr(processor, "video_post_id", parent_post_id)
                        
                        video_url, poster_url = _extract_video_urls(video_content)
                        if video_url:
                            break
                        logger.warning(
                            "NSFW video parentPostId empty result, retrying parentPost mode: "
                            f"{task_tag}, attempt={p_attempt}/{data.parent_post_empty_retry}"
                        )
                        if p_attempt < data.parent_post_empty_retry:
                            await asyncio.sleep(data.parent_post_empty_retry_delay)
                else:
                    logger.warning(
                        f"NSFW video parentPostId unavailable, fallback upload path: {task_tag}"
                    )
                    response_stream = await VideoService().generate_from_image(
                        token=task_token,
                        prompt=task_prompt,
                        image_url=image_url,
                        aspect_ratio=ratio,
                        video_length=effective_video_length,
                        resolution=effective_resolution,
                        preset=task_preset,
                    )
                    processor = VideoCollectProcessor(
                        "grok-imagine-1.0-video",
                        task_token,
                        upscale_on_finish=data.upscale,
                    )
                    raw_video_response = await processor.process(response_stream)
                    video_content = (
                        raw_video_response.get("choices", [{}])[0]
                        .get("message", {})
                        .get("content", "")
                    )
                    # [MỚI] Trích xuất `post_id`
                    task_post_id = raw_video_response.get("post_id") or getattr(processor, "video_post_id", "")

                    video_url, poster_url = _extract_video_urls(video_content)

                # Khi luồng `parentPostId` không tạo ra kết quả, tự động hạ cấp sang luồng tải lên ảnh và thử lại một lần
                if used_parent_post and not video_url:
                    if data.text_video_fallback:
                        logger.warning(
                            "NSFW video parentPostId empty result, fallback text2video path: "
                            f"{task_tag}"
                        )
                        text_video_prompt = (
                            f"{_build_imagine_public_url(parent_post_id)} {task_prompt}".strip()
                        )
                        response_stream = await VideoService().generate(
                            token=task_token,
                            prompt=text_video_prompt,
                            aspect_ratio=ratio,
                            video_length=effective_video_length,
                            resolution_name=effective_resolution,
                            preset=task_preset,
                        )
                        processor = VideoCollectProcessor(
                            "grok-imagine-1.0-video",
                            task_token,
                            upscale_on_finish=data.upscale,
                        )
                        raw_video_response = await processor.process(response_stream)
                        video_content = (
                            raw_video_response.get("choices", [{}])[0]
                            .get("message", {})
                            .get("content", "")
                        )
                        # [MỚI] Trích xuất `post_id`
                        task_post_id = raw_video_response.get("post_id") or getattr(processor, "video_post_id", task_post_id)

                        video_url, poster_url = _extract_video_urls(video_content)

                    if data.parent_post_only:
                        if not video_url:
                            logger.warning(
                                "NSFW video parentPostId empty result, keep parentPost-only mode: "
                                f"{task_tag}"
                            )
                    else:
                        if not video_url:
                            logger.warning(
                                f"NSFW video parentPostId empty result, fallback upload path: {task_tag}"
                            )
                            response_stream = await VideoService().generate_from_image(
                                token=task_token,
                                prompt=task_prompt,
                                image_url=image_url,
                                aspect_ratio=ratio,
                                video_length=effective_video_length,
                                resolution=effective_resolution,
                                preset=task_preset,
                            )
                            processor = VideoCollectProcessor(
                                "grok-imagine-1.0-video",
                                task_token,
                                upscale_on_finish=data.upscale,
                            )
                            raw_video_response = await processor.process(response_stream)
                            video_content = (
                                raw_video_response.get("choices", [{}])[0]
                                .get("message", {})
                                .get("content", "")
                            )
                            # [MỚI] Trích xuất `post_id`
                            task_post_id = raw_video_response.get("post_id") or getattr(processor, "video_post_id", task_post_id)

                            video_url, poster_url = _extract_video_urls(video_content)
                if used_parent_post and data.parent_post_only and not video_url:
                    return {
                        "index": index,
                        "image_url": image_url,
                        "parent_post_id": parent_post_id,
                        "error": "parent_post_video_not_ready",
                        "url": "",
                        "poster_url": "",
                        "content": video_content,
                    }
                return {
                    "index": index,
                    "image_url": image_url,
                    "content": video_content,
                    "url": _clean_url(video_url),
                    "poster_url": _clean_url(poster_url),
                    "parent_post_id": parent_post_id,
                }
            except Exception as e:
                logger.warning(f"NSFW video failed: {task_tag}, error={e}")
                # Thu cuu `post_id` tu processor (chi dung cho ghi nhan noi bo, khong tra ve nua)
                rescue_post_id = getattr(locals().get("processor"), "video_post_id", "") or task_post_id
                return {
                    "index": index,
                    "image_url": image_url,
                    "parent_post_id": parent_post_id,
                    "error": str(e),
                    "url": "",
                    "poster_url": "",
                    "content": "",
                }

    video_tasks = [
        _gen_video(image_url, idx + 1, video_task_tokens[idx])
        for idx, image_url in enumerate(images)
    ]
    video_results = await asyncio.gather(*video_tasks, return_exceptions=False)
    response_payload["videos"] = video_results

    # Chi xuat lien ket sach de tranh viec client trich xuat lai JSON goc gay lap lien ket ban.
    clean_links: List[str] = []
    seen_links: set[str] = set()

    for u in images:
        cu = _clean_url(u)
        if cu and cu not in seen_links:
            seen_links.add(cu)
            clean_links.append(cu)

    for item in video_results:
        for k in ("url", "poster_url"):
            cu = _clean_url(item.get(k, ""))
            if cu and cu not in seen_links:
                seen_links.add(cu)
                clean_links.append(cu)

    lines = ["Liên kết trả về:"]
    for idx, u in enumerate(clean_links, 1):
        lines.append(f"{idx}. {u}")

    response_payload["result"] = "\n".join(lines)
    return response_payload


@router.post("/nsfw")
async def generate_nsfw(data: NSFWRequest, request: Request) -> Dict[str, Any]:
    task = asyncio.create_task(_generate_nsfw_inner(data))
    try:
        while True:
            done, _ = await asyncio.wait({task}, timeout=0.2)
            if done:
                break
            if await request.is_disconnected():
                logger.info(
                    "NSFW interrupted by client disconnect: "
                    f"aspect_ratio={data.aspect_ratio}, ratio={data.ratio}, size={data.size}, "
                    f"image_parallel={data.image_parallel}, "
                    f"video_parallel={data.video_parallel}"
                )
                task.cancel()
                raise HTTPException(status_code=499, detail="client_closed")
        return await task
    except AppException as exc:
        if not task.done():
            task.cancel()
        return _tool_error_response(exc)
    except asyncio.CancelledError:
        logger.info("NSFW task cancelled after disconnect")
        raise HTTPException(status_code=499, detail="client_closed")
    except Exception as exc:
        if not task.done():
            task.cancel()
        logger.exception(f"NSFW unexpected error: {exc}")
        return _tool_error_response(
            AppException(
                message="NSFW processing failed due to internal error",
                error_type=ErrorType.SERVER.value,
                code="nsfw_internal_error",
                status_code=500,
            )
        )
    finally:
        if not task.done():
            logger.info("NSFW force-cancel unfinished task")
            task.cancel()
