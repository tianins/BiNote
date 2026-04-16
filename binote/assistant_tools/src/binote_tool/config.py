from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

from .models import BrowserCookieConfig


ASSISTANT_TOOLS_DIR = Path(__file__).resolve().parents[2]
SKILL_ROOT_DIR = ASSISTANT_TOOLS_DIR.parent
DEFAULT_ENV_CANDIDATES = [
    ASSISTANT_TOOLS_DIR / ".env",
    SKILL_ROOT_DIR / ".env",
]


@dataclass(frozen=True)
class Settings:
    soniox_api_key: str
    lark_profile: str | None
    bilibili_cookie: str | None
    bilibili_browser_cookie_source: BrowserCookieConfig | None
    cache_dir: Path


def _get_optional_env(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    return value or None


def _load_bilibili_browser_cookie_source() -> BrowserCookieConfig | None:
    browser = _get_optional_env("BILIBILI_COOKIES_FROM_BROWSER")
    if not browser:
        return None
    return BrowserCookieConfig(
        browser=browser.lower(),
        profile=_get_optional_env("BILIBILI_BROWSER_PROFILE"),
        keyring=(_get_optional_env("BILIBILI_BROWSER_KEYRING") or "").upper() or None,
        container=_get_optional_env("BILIBILI_BROWSER_CONTAINER"),
    )


def load_settings(env_path: Path | None = None) -> Settings:
    if env_path is not None:
        if env_path.exists():
            load_dotenv(env_path)
    else:
        for candidate in DEFAULT_ENV_CANDIDATES:
            if candidate.exists():
                load_dotenv(candidate)
                break

    soniox_api_key = _get_optional_env("SONIOX_API_KEY") or ""
    if not soniox_api_key:
        raise ValueError("Missing SONIOX_API_KEY in environment.")

    return Settings(
        soniox_api_key=soniox_api_key,
        lark_profile=_get_optional_env("LARK_PROFILE"),
        bilibili_cookie=_get_optional_env("BILIBILI_COOKIE"),
        bilibili_browser_cookie_source=_load_bilibili_browser_cookie_source(),
        cache_dir=ASSISTANT_TOOLS_DIR / "cache",
    )
