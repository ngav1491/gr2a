"""
Router API danh rieng cho thao tac video
"""

import asyncio
from typing import Optional
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.services.grok.services.video import VideoService
from app.core.auth import verify_api_key
from app.core.logger import logger
from app.core.exceptions import ValidationException
from app.api.v1.chat import _build_streaming_response, _chat_error_as_success_response, _video_error_message

router = APIRouter(tags=["Video"])

class VideoExtendRequest(BaseModel):
    """Yeu cau keo dai video"""
    model: str = Field("grok-imagine-1.0-video", description="Ten mo hinh")
    post_id: str = Field(..., description="post_id cua video goc")
    prompt: Optional[str] = Field(None, description="Mo ta bo sung de keo dai")
    video_length: Optional[int] = Field(6, description="Thoi luong keo dai (6/10/15)")
    aspect_ratio: Optional[str] = Field("16:9", description="Ti le video")
    resolution: Optional[str] = Field("480p", description="Do phan giai (480p/720p)")
    stream: Optional[bool] = Field(True, description="Co tra ve theo stream hay khong")
    n: Optional[int] = Field(None, ge=1, le=4, description="So luong tao ra (1-4, chi ap dung cho non-stream)")
    concurrent: Optional[int] = Field(None, ge=1, le=4, description="So video xu ly dong thoi (1-4, chi ap dung cho non-stream)")
    video_extension_start_time: Optional[float] = Field(None, description="Thoi diem bat dau keo dai")
    stitch_with_extend: Optional[bool] = Field(True, description="Co ghep voi video truoc do hay khong")

@router.post("/video/extend", dependencies=[Depends(verify_api_key)])
async def extend_video(request: VideoExtendRequest, raw_request: Request):
    """API chuyen dung de keo dai video"""
    logger.info(f"Video extension requested via dedicated API: post_id={request.post_id}")
    
    # Tu dong dieu chinh do lech va ap dung gioi han 30 giay
    # Thoi luong keo dai cua Grok co dinh la 6s hoac 10s, tong do dai toi da 30s
    extension_start = request.video_extension_start_time or 0.0
    requested_length = request.video_length or 6

    # Neu do dai nguoi dung yeu cau vuot qua phan dung luong con lai trong 30 giay, chung ta se "lua thoi diem bat dau som hon" de chua duoc do dai do,
    # nhung tong do dai van khong duoc vuot 30 giay. Neu lui ve 0 van khong du, lop duoi se xu ly.
    if extension_start + requested_length > 30.0:
        new_start = max(0.0, 30.0 - requested_length)
        logger.info(
            f"Optimizing extension start time: {extension_start}s -> {new_start}s "
            f"to fit {requested_length}s extension (total capped at 30s)"
        )
        extension_start = new_start
    
    video_length = requested_length

    # Tao tham so tuong thich voi VideoService.completions
    # Neu khong truyen prompt, truyen None hoac rong; VideoService se xu ly thanh lenh animate mac dinh
    messages = []
    if request.prompt:
        messages.append({"role": "user", "content": request.prompt})
    else:
        # Ke ca de trong, VideoService van xu ly; tai day dam bao co it nhat mot message user de trich xuat
        messages.append({"role": "user", "content": ""})

    video_concurrent = int(request.n or request.concurrent or 1)
    if request.stream and video_concurrent > 1:
        raise ValidationException(
            message="Streaming is only supported when n=1",
            param="n",
            code="invalid_stream_concurrent",
        )

    try:
        async def _run_single(single_stream: bool):
            return await VideoService.completions(
                model=request.model,
                messages=messages,
                stream=single_stream,
                aspect_ratio=request.aspect_ratio or "16:9",
                video_length=video_length,
                resolution=request.resolution or "480p",
                extend_post_id=request.post_id,
                video_extension_start_time=extension_start,
                stitch_with_extend=request.stitch_with_extend,
            )

        if video_concurrent <= 1:
            result = await _run_single(bool(request.stream))
        else:
            results = await asyncio.gather(*[_run_single(False) for _ in range(video_concurrent)])
            merged = dict(results[0]) if results else {
                "id": "",
                "object": "chat.completion",
                "created": 0,
                "model": request.model,
                "choices": [],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            }

            choices = []
            usage_prompt = 0
            usage_completion = 0
            usage_total = 0
            for idx, item in enumerate(results):
                raw_choice = (
                    item.get("choices", [{}])[0]
                    if isinstance(item.get("choices"), list) and item.get("choices")
                    else {}
                )
                choice = dict(raw_choice)
                choice["index"] = idx
                choices.append(choice)

                usage = item.get("usage", {}) if isinstance(item, dict) else {}
                usage_prompt += int(usage.get("prompt_tokens", 0) or 0)
                usage_completion += int(usage.get("completion_tokens", 0) or 0)
                usage_total += int(usage.get("total_tokens", 0) or 0)

            merged["choices"] = choices
            merged["usage"] = {
                "prompt_tokens": usage_prompt,
                "completion_tokens": usage_completion,
                "total_tokens": usage_total,
            }
            result = merged
        
        if request.stream:
            return _build_streaming_response(result, raw_request, request.model)
        else:
            return result
            
    except Exception as e:
        logger.error(f"Video extension API error: {e}")
        return _chat_error_as_success_response(request.model, _video_error_message(e))
