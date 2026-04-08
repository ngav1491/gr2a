import unittest
from unittest.mock import patch

from curl_cffi.requests.errors import RequestsError

from app.core.exceptions import UpstreamException
from app.services.reverse.assets_delete import AssetsDeleteReverse
from app.services.reverse.assets_list import AssetsListReverse
from app.services.reverse.rate_limits import RateLimitsReverse
from app.services.reverse.video_upscale import VideoUpscaleReverse


class FakeSession:
    def __init__(self):
        self.calls = 0

    async def post(self, *args, **kwargs):
        self.calls += 1
        raise RequestsError(
            "Failed to perform, curl: (28) Connection timed out after 60001 milliseconds."
        )

    async def get(self, *args, **kwargs):
        self.calls += 1
        raise RequestsError(
            "Failed to perform, curl: (28) Connection timed out after 60001 milliseconds."
        )

    async def delete(self, *args, **kwargs):
        self.calls += 1
        raise RequestsError(
            "Failed to perform, curl: (28) Connection timed out after 60001 milliseconds."
        )


class Phase2RetryTest(unittest.IsolatedAsyncioTestCase):
    def _config_values(self):
        return {
            "proxy.base_proxy_url": "",
            "proxy.asset_proxy_url": "",
            "proxy.browser": "chrome136",
            "usage.timeout": 60,
            "video.timeout": 60,
            "asset.list_timeout": 60,
            "asset.delete_timeout": 60,
            "retry.max_retry": 3,
            "retry.retry_status_codes": [401, 403, 429],
            "retry.retry_budget": 60.0,
            "retry.retry_backoff_base": 0.0,
            "retry.retry_backoff_factor": 1.0,
            "retry.retry_backoff_max": 0.0,
            "proxy.user_agent": "Mozilla/5.0",
            "proxy.cf_cookies": "",
            "proxy.cf_clearance": "",
            "proxy.enabled": False,
        }

    async def test_rate_limits_transport_timeout_is_retried_and_wrapped(self):
        session = FakeSession()
        with patch("app.services.reverse.rate_limits.get_config") as mock_get_config:
            values = self._config_values()
            mock_get_config.side_effect = lambda key: values.get(key)

            with self.assertRaises(UpstreamException) as ctx:
                await RateLimitsReverse.request(session, "fake-token")

        self.assertEqual(session.calls, 3)
        self.assertEqual(ctx.exception.details["status"], 599)

    async def test_video_upscale_transport_timeout_is_retried_and_wrapped(self):
        session = FakeSession()
        with patch("app.services.reverse.video_upscale.get_config") as mock_get_config:
            values = self._config_values()
            mock_get_config.side_effect = lambda key: values.get(key)

            with self.assertRaises(UpstreamException) as ctx:
                await VideoUpscaleReverse.request(session, "fake-token", "video-1")

        self.assertEqual(session.calls, 3)
        self.assertEqual(ctx.exception.details["status"], 599)

    async def test_assets_list_transport_timeout_is_retried_and_wrapped(self):
        session = FakeSession()
        with patch("app.services.reverse.assets_list.get_config") as mock_get_config:
            values = self._config_values()
            mock_get_config.side_effect = lambda key: values.get(key)

            with self.assertRaises(UpstreamException) as ctx:
                await AssetsListReverse.request(session, "fake-token", {"page": 1})

        self.assertEqual(session.calls, 3)
        self.assertEqual(ctx.exception.details["status"], 599)

    async def test_assets_delete_transport_timeout_is_retried_and_wrapped(self):
        session = FakeSession()
        with patch("app.services.reverse.assets_delete.get_config") as mock_get_config:
            values = self._config_values()
            mock_get_config.side_effect = lambda key: values.get(key)

            with self.assertRaises(UpstreamException) as ctx:
                await AssetsDeleteReverse.request(session, "fake-token", "asset-1")

        self.assertEqual(session.calls, 3)
        self.assertEqual(ctx.exception.details["status"], 599)


if __name__ == "__main__":
    unittest.main()
