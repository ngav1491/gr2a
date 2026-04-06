"""Quan ly cau hinh — doc tu proxy.* trong app config, ho tro thay doi tren bang dieu khien co hieu luc ngay"""

GROK_URL = "https://grok.com"


def _get(key: str, default=None):
    """Doc cau hinh proxy.* tu app config"""
    from app.core.config import get_config
    return get_config(f"proxy.{key}", default)


def get_flaresolverr_url() -> str:
    return _get("flaresolverr_url", "") or ""


def _get_int(key: str, default: int, min_value: int) -> int:
    raw = _get(key, default)
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return max(default, min_value)
    if value < min_value:
        return min_value
    return value


def get_refresh_interval() -> int:
    return _get_int("refresh_interval", 600, 60)


def get_timeout() -> int:
    return _get_int("timeout", 60, 60)


def get_proxy() -> str:
    """Su dung URL proxy co ban de dam bao IP thoat ra nhat quan"""
    return _get("base_proxy_url", "") or ""


def is_enabled() -> bool:
    return bool(_get("enabled", False))
