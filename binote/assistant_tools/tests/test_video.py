from __future__ import annotations

from pathlib import Path

from binote_tool.video import BilibiliFetcher


def test_srt_to_text_removes_indices_and_timestamps() -> None:
    srt = "\n".join(
        [
            "1",
            "00:00:00,000 --> 00:00:01,500",
            "你好，世界",
            "",
            "2",
            "00:00:02,000 --> 00:00:03,000",
            "第二句",
            "",
        ]
    )

    assert BilibiliFetcher._srt_to_text(srt) == "你好，世界 第二句"


def test_extract_transcript_from_subtitles_prefers_ai_zh() -> None:
    info = {
        "subtitles": {
            "en": [{"ext": "srt", "data": "1\n00:00:00,000 --> 00:00:01,000\nhello\n"}],
            "ai-zh": [{"ext": "srt", "data": "1\n00:00:00,000 --> 00:00:01,000\n你好\n"}],
        }
    }

    transcript = BilibiliFetcher().extract_transcript_from_subtitles(info)

    assert transcript is not None
    assert transcript.text == "你好"
    assert transcript.source == "subtitle:ai-zh"


def test_fetch_video_asset_skips_audio_download_when_subtitle_exists(tmp_path: Path) -> None:
    class FakeFetcher(BilibiliFetcher):
        def extract_info(self, url: str) -> dict:
            return {
                "id": "BV-test",
                "title": "Test",
                "webpage_url": url,
                "uploader": "tester",
                "duration": 1,
                "subtitles": {
                    "ai-zh": [{"ext": "srt", "data": "1\n00:00:00,000 --> 00:00:01,000\n字幕内容\n"}]
                },
            }

        def download_audio(self, url: str, output_dir: Path) -> Path:
            raise AssertionError("download_audio should not be called when subtitle transcript exists")

    result = FakeFetcher().fetch_video_asset("https://example.com/video", tmp_path)

    assert result.transcript is not None
    assert result.transcript.text == "字幕内容"
    assert result.asset.audio_path is None
