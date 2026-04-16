from __future__ import annotations

from pathlib import Path

from binote_tool.config import load_settings
from binote_tool.models import BrowserCookieConfig
from binote_tool.video import BilibiliFetcher


def test_load_settings_reads_browser_cookie_config(monkeypatch, tmp_path: Path) -> None:
    env_path = tmp_path / ".env"
    env_path.write_text(
        "\n".join(
            [
                "SONIOX_API_KEY=test-key",
                "BILIBILI_COOKIES_FROM_BROWSER=edge",
                "BILIBILI_BROWSER_PROFILE=Default",
                "BILIBILI_BROWSER_KEYRING=basictext",
                "BILIBILI_BROWSER_CONTAINER=none",
                "BILIBILI_COOKIE=SESSDATA=fallback",
            ]
        ),
        encoding="utf-8",
    )

    for key in [
        "SONIOX_API_KEY",
        "BILIBILI_COOKIES_FROM_BROWSER",
        "BILIBILI_BROWSER_PROFILE",
        "BILIBILI_BROWSER_KEYRING",
        "BILIBILI_BROWSER_CONTAINER",
        "BILIBILI_COOKIE",
    ]:
        monkeypatch.delenv(key, raising=False)

    settings = load_settings(env_path)

    assert settings.bilibili_cookie == "SESSDATA=fallback"
    assert settings.bilibili_browser_cookie_source == BrowserCookieConfig(
        browser="edge",
        profile="Default",
        keyring="BASICTEXT",
        container="none",
    )


def test_fetcher_prefers_browser_cookies_over_raw_cookie_header(tmp_path: Path) -> None:
    fetcher = BilibiliFetcher(
        browser_cookie_source=BrowserCookieConfig(
            browser="chrome",
            profile="Profile 1",
            keyring="BASICTEXT",
            container=None,
        ),
        cookie="SESSDATA=fallback",
    )

    opts = fetcher._base_opts(tmp_path)

    assert opts["cookiesfrombrowser"] == ("chrome", "Profile 1", "BASICTEXT", None)
    assert "http_headers" not in opts


def test_fetcher_uses_raw_cookie_header_as_fallback(tmp_path: Path) -> None:
    fetcher = BilibiliFetcher(cookie="SESSDATA=fallback; bili_jct=test")

    opts = fetcher._base_opts(tmp_path)

    assert opts["http_headers"] == {"Cookie": "SESSDATA=fallback; bili_jct=test"}
    assert "cookiesfrombrowser" not in opts
