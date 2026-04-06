"""
Tien ich dung chung cho phan hoi streaming
"""

from typing import AsyncGenerator

from app.core.logger import logger
from app.services.grok.services.model import ModelService
from app.services.token import EffortType


async def wrap_stream_with_usage(
    stream: AsyncGenerator, token_mgr, token: str, model: str
) -> AsyncGenerator:
    """
    Bao goi phan hoi streaming va ghi nhan muc su dung khi hoan tat

    Args:
        stream: AsyncGenerator goc
        token_mgr: Thuc the TokenManager
        token: Chuoi Token
        model: Ten mo hinh
    """
    success = False
    try:
        async for chunk in stream:
            yield chunk
        success = True
    finally:
        if success:
            try:
                model_info = ModelService.get(model)
                effort = (
                    EffortType.HIGH
                    if (model_info and model_info.cost.value == "high")
                    else EffortType.LOW
                )
                await token_mgr.consume(token, effort)
                logger.debug(
                    f"Stream completed, recorded usage for token {token[:10]}... (effort={effort.value})"
                )
            except Exception as e:
                logger.warning(f"Failed to record stream usage: {e}")


__all__ = ["wrap_stream_with_usage"]
