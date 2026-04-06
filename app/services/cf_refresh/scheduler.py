"""Bộ lập lịch định kỳ: làm mới `cf_clearance` theo chu kỳ trong tiến trình grok2api."""

import asyncio

from loguru import logger

from .config import get_refresh_interval, get_flaresolverr_url, is_enabled
from .solver import solve_cf_challenge

_task: asyncio.Task | None = None


async def _update_app_config(
    cf_cookies: str,
    user_agent: str = "",
    browser: str = "",
    cf_clearance: str = "",
) -> bool:
    """Cập nhật trực tiếp cấu hình runtime của grok2api."""
    try:
        from app.core.config import config

        proxy_update = {"cf_cookies": cf_cookies}
        if cf_clearance:
            proxy_update["cf_clearance"] = cf_clearance
        if user_agent:
            proxy_update["user_agent"] = user_agent
        if browser:
            proxy_update["browser"] = browser

        await config.update({"proxy": proxy_update})

        logger.info(f"Đã cập nhật cấu hình: cf_cookies (độ dài {len(cf_cookies)}), fingerprint: {browser}")
        if user_agent:
            logger.info(f"Đã cập nhật cấu hình: user_agent = {user_agent}")
        return True
    except Exception as e:
        logger.error(f"Cập nhật cấu hình thất bại: {e}")
        return False


async def refresh_once() -> bool:
    """Thực thi một lần quy trình làm mới."""
    logger.info("=" * 50)
    logger.info("Bắt đầu làm mới cf_clearance...")

    result = await solve_cf_challenge()
    if not result:
        logger.error("Làm mới thất bại: không lấy được cf_clearance")
        return False

    success = await _update_app_config(
        cf_cookies=result["cookies"],
        cf_clearance=result.get("cf_clearance", ""),
        user_agent=result.get("user_agent", ""),
        browser=result.get("browser", ""),
    )

    if success:
        logger.info("Làm mới hoàn tất")
    else:
        logger.error("Làm mới thất bại: cập nhật cấu hình thất bại")

    return success


async def _scheduler_loop():
    """Vòng lặp lập lịch nền."""
    logger.info(
        f"cf_refresh scheduler started (FlareSolverr: {get_flaresolverr_url()}, interval: {get_refresh_interval()}s)"
    )

    # Làm mới theo chu kỳ (mỗi vòng lặp đều đọc lại cấu hình, hỗ trợ thay đổi trên bảng điều khiển có hiệu lực ngay)
    while True:
        if is_enabled():
            await refresh_once()
        else:
            logger.debug("cf_refresh disabled, skip refresh")
        interval = get_refresh_interval()
        await asyncio.sleep(interval)


def start():
    """Khởi động tác vụ làm mới nền."""
    global _task
    if _task is not None:
        return
    _task = asyncio.get_event_loop().create_task(_scheduler_loop())
    logger.info("cf_refresh background task started")


def stop():
    """Dừng tác vụ làm mới nền."""
    global _task
    if _task is not None:
        _task.cancel()
        _task = None
        logger.info("cf_refresh background task stopped")
