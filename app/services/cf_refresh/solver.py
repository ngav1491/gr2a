"""
Tự động lấy `cf_clearance` thông qua FlareSolverr

FlareSolverr là một dịch vụ Docker, chạy trình duyệt Chrome bên trong,
tự động xử lý thử thách Cloudflare (bao gồm Turnstile), không cần GUI.
"""

import asyncio
import json
from typing import Optional, Dict
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError

from loguru import logger

from .config import GROK_URL, get_timeout, get_proxy, get_flaresolverr_url


def _extract_all_cookies(cookies: list[dict]) -> str:
    """Chuyển danh sách cookie FlareSolverr trả về thành định dạng chuỗi."""
    return "; ".join([f"{c.get('name')}={c.get('value')}" for c in cookies])


def _extract_cookie_value(cookies: list[dict], name: str) -> str:
    for cookie in cookies:
        if cookie.get("name") == name:
            return cookie.get("value") or ""
    return ""


def _extract_user_agent(solution: dict) -> str:
    """Trích xuất `User-Agent` từ `solution` của FlareSolverr."""
    return solution.get("userAgent", "")


def _extract_browser_profile(user_agent: str) -> str:
    """Trích xuất mã nhận dạng dạng `chromeXXX` từ `User-Agent`."""
    import re
    match = re.search(r"Chrome/(\d+)", user_agent)
    if match:
        return f"chrome{match.group(1)}"
    return "chrome120"


async def solve_cf_challenge() -> Optional[Dict[str, str]]:
    """
    Truy cập `grok.com` thông qua FlareSolverr, tự động vượt thử thách Cloudflare và trích xuất `cf_clearance`.

    Returns:
        Khi thành công trả về `{"cookies": "...", "user_agent": "..."}`, nếu thất bại trả về `None`.
    """
    flaresolverr_url = get_flaresolverr_url()
    cf_timeout = get_timeout()
    proxy = get_proxy()

    if not flaresolverr_url:
        logger.error("Chưa cấu hình địa chỉ FlareSolverr, không thể làm mới cf_clearance")
        return None

    url = f"{flaresolverr_url.rstrip('/')}/v1"

    payload = {
        "cmd": "request.get",
        "url": GROK_URL,
        "maxTimeout": cf_timeout * 1000,
    }

    if proxy:
        payload["proxy"] = {"url": proxy}

    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}

    logger.info(f"Đang truy cập {GROK_URL} qua FlareSolverr...")
    logger.debug(f"Địa chỉ FlareSolverr: {url}")

    req = urllib_request.Request(url, data=body, method="POST", headers=headers)

    try:
        def _post():
            with urllib_request.urlopen(req, timeout=cf_timeout + 30) as resp:
                return json.loads(resp.read().decode("utf-8"))

        result = await asyncio.to_thread(_post)

        status = result.get("status", "")
        if status != "ok":
            message = result.get("message", "unknown error")
            logger.error(f"FlareSolverr trả về lỗi: {status} - {message}")
            return None

        solution = result.get("solution", {})
        cookies = solution.get("cookies", [])

        if not cookies:
            logger.error("FlareSolverr truy cập thành công nhưng không trả về cookies")
            return None

        cookie_str = _extract_all_cookies(cookies)
        clearance = _extract_cookie_value(cookies, "cf_clearance")
        ua = _extract_user_agent(solution)
        browser = _extract_browser_profile(ua)
        logger.info(f"Đã lấy cookies thành công (số lượng: {len(cookies)}), fingerprint: {browser}")

        return {
            "cookies": cookie_str,
            "cf_clearance": clearance,
            "user_agent": ua,
            "browser": browser,
        }

    except HTTPError as e:
        body_text = e.read().decode("utf-8", "replace")[:300]
        logger.error(f"Yêu cầu FlareSolverr thất bại: {e.code} - {body_text}")
        return None
    except URLError as e:
        logger.error(f"Không thể kết nối tới FlareSolverr ({flaresolverr_url}): {e.reason}")
        logger.info("Hãy xác nhận dịch vụ FlareSolverr đã khởi động: docker run -p 8191:8191 ghcr.io/flaresolverr/flaresolverr:latest")
        return None
    except Exception as e:
        logger.error(f"Yêu cầu gặp ngoại lệ: {e}")
        return None
