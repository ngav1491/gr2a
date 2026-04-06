"""
Cau hinh mac dinh cua dich vu Grok

Tep nay doc `config.defaults.toml` lam nguon gia tri mac dinh cho dich vu Grok.
"""

from pathlib import Path
import tomllib

from app.core.logger import logger

DEFAULTS_FILE = Path(__file__).resolve().parent.parent.parent.parent / "config.defaults.toml"

# Cau hinh mac dinh cua dich vu Grok(duoc doc tu config.defaults.toml va cache khi runtime)
GROK_DEFAULTS: dict = {}


def get_grok_defaults():
    """Lay cau hinh mac dinh cua Grok"""
    global GROK_DEFAULTS
    if GROK_DEFAULTS:
        return GROK_DEFAULTS
    if not DEFAULTS_FILE.exists():
        logger.warning(f"Defaults file not found: {DEFAULTS_FILE}")
        return GROK_DEFAULTS
    try:
        with DEFAULTS_FILE.open("rb") as f:
            GROK_DEFAULTS = tomllib.load(f)
    except Exception as e:
        logger.warning(f"Failed to load defaults from {DEFAULTS_FILE}: {e}")
    return GROK_DEFAULTS


__all__ = ["GROK_DEFAULTS", "get_grok_defaults"]
