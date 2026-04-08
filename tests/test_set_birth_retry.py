import unittest
from unittest.mock import patch

from curl_cffi.requests.errors import RequestsError

from app.core.exceptions import UpstreamException
from app.services.reverse.set_birth import SetBirthReverse


class FakeSession:
    def __init__(self):
        self.calls = 0

    async def post(self, *args, **kwargs):
        self.calls += 1
        raise RequestsError(
            "Failed to perform, curl: (28) Connection timed out after 60001 milliseconds."
        )


class SetBirthRetryTest(unittest.IsolatedAsyncioTestCase):
    async def test_transport_timeout_is_retried_and_wrapped(self):
        session = FakeSession()

        with patch("app.services.reverse.set_birth.get_config") as mock_get_config:
            values = {
                "proxy.base_proxy_url": "",
                "proxy.browser": "chrome136",
                "nsfw.timeout": 60,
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
            mock_get_config.side_effect = lambda key: values.get(key)

            with self.assertRaises(UpstreamException) as ctx:
                await SetBirthReverse.request(session, "fake-token")

        self.assertEqual(session.calls, 3)
        self.assertEqual(ctx.exception.details["status"], 599)


if __name__ == "__main__":
    unittest.main()
