"""
Reverse interface: rate limits.
"""

import orjson
from typing import Any
from curl_cffi.requests import AsyncSession
from curl_cffi.requests.errors import RequestsError

from app.core.logger import logger
from app.core.config import get_config
from app.core.exceptions import UpstreamException
from app.services.reverse.utils.headers import build_headers
from app.services.reverse.utils.retry import retry_on_status

RATE_LIMITS_API = "https://grok.com/rest/rate-limits"


def _is_transient_network_error(err: Exception) -> bool:
    s = str(err or "").lower()
    keywords = (
        "curl: (28)",
        "curl: (35)",
        "tls connect error",
        "ssl connect error",
        "failed to connect",
        "couldn't connect",
        "connection timed out",
        "connection reset",
        "network is unreachable",
        "timed out",
    )
    return any(k in s for k in keywords)


class RateLimitsReverse:
    """/rest/rate-limits reverse interface."""

    @staticmethod
    async def request(session: AsyncSession, token: str) -> Any:
        """Fetch rate limits from Grok.

        Args:
            session: AsyncSession, the session to use for the request.
            token: str, the SSO token.

        Returns:
            Any: The response from the request.
        """
        try:
            # Get proxies
            base_proxy = get_config("proxy.base_proxy_url")
            proxies = {"http": base_proxy, "https": base_proxy} if base_proxy else None

            # Build headers
            headers = build_headers(
                cookie_token=token,
                content_type="application/json",
                origin="https://grok.com",
                referer="https://grok.com/",
            )

            # Build payload
            payload = {
                "requestKind": "DEFAULT",
                "modelName": "grok-4-1-thinking-1129",
            }

            # Curl Config
            timeout = get_config("usage.timeout")
            browser = get_config("proxy.browser")

            async def _do_request():
                try:
                    response = await session.post(
                        RATE_LIMITS_API,
                        headers=headers,
                        data=orjson.dumps(payload),
                        timeout=timeout,
                        proxies=proxies,
                        impersonate=browser,
                    )
                except RequestsError as e:
                    if _is_transient_network_error(e):
                        raise UpstreamException(
                            message=f"RateLimitsReverse transient network error: {e}",
                            details={"status": 599, "error": str(e)},
                        ) from e
                    raise

                if response.status_code != 200:
                    logger.error(
                        f"RateLimitsReverse: Request failed, {response.status_code}",
                        extra={"error_type": "UpstreamException"},
                    )
                    raise UpstreamException(
                        message=f"RateLimitsReverse: Request failed, {response.status_code}",
                        details={"status": response.status_code},
                    )

                return response

            return await retry_on_status(
                _do_request,
                retry_status_codes=[502, 599],
            )

        except Exception as e:
            # Handle upstream exception
            if isinstance(e, UpstreamException):
                status = None
                if e.details and "status" in e.details:
                    status = e.details["status"]
                else:
                    status = getattr(e, "status_code", None)
                raise

            # Handle other non-upstream exceptions
            logger.error(
                f"RateLimitsReverse: Request failed, {str(e)}",
                extra={"error_type": type(e).__name__},
            )
            raise UpstreamException(
                message=f"RateLimitsReverse: Request failed, {str(e)}",
                details={"status": 502, "error": str(e)},
            )


__all__ = ["RateLimitsReverse"]
