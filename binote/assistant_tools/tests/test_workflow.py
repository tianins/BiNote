from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import json

from binote_tool.models import TranscriptResult, VideoAsset, VideoFetchResult
import sys
import types

soniox_module = types.ModuleType("soniox")
soniox_module.SonioxClient = object
soniox_types_module = types.ModuleType("soniox.types")
soniox_types_module.CreateTranscriptionConfig = object
sys.modules.setdefault("soniox", soniox_module)
sys.modules.setdefault("soniox.types", soniox_types_module)

from binote_tool.workflow import process_bilibili_video


def test_process_bilibili_video_only_transcribes_and_returns_artifacts(
    monkeypatch, tmp_path: Path
) -> None:
    cache_dir = tmp_path / "cache"
    metadata_path = cache_dir / "BV-test" / "metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(
            {
                "id": "BV-test",
                "title": "Test Video",
                "url": "https://example.com/video",
                "uploader": "tester",
                "duration": 12.3,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    class FakeFetcher:
        def __init__(self, cookie=None, browser_cookie_source=None) -> None:
            self.cookie = cookie
            self.browser_cookie_source = browser_cookie_source

        def fetch_video_asset(self, url: str, cache_root: Path) -> VideoFetchResult:
            assert cache_root == cache_dir
            return VideoFetchResult(
                asset=VideoAsset(
                    video_id="BV-test",
                    title="Test Video",
                    url=url,
                    uploader="tester",
                    duration=12.3,
                    audio_path=None,
                    metadata_path=metadata_path,
                ),
                transcript=TranscriptResult(text="转录内容", source="subtitle:ai-zh"),
            )

    monkeypatch.setattr("binote_tool.workflow.BilibiliFetcher", FakeFetcher)

    settings = SimpleNamespace(
        soniox_api_key="test-key",
        lark_profile=None,
        bilibili_cookie=None,
        bilibili_browser_cookie_source=None,
        cache_dir=cache_dir,
    )

    result = process_bilibili_video("https://example.com/video", settings=settings)

    assert result.document is None
    assert result.summary == "转录内容"
    assert result.warning is None
    assert result.video_id == "BV-test"
    assert result.cache_dir == cache_dir / "BV-test"
    assert result.transcript_path == cache_dir / "BV-test" / "transcript.txt"
    assert result.summary_path == cache_dir / "BV-test" / "summary.md"
    assert result.metadata_path == metadata_path
    assert result.transcript_path.read_text(encoding="utf-8") == "转录内容"
