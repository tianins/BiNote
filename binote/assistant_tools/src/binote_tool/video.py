from __future__ import annotations

from typing import TYPE_CHECKING
from pathlib import Path
import json
import re
import tempfile

from .models import BrowserCookieConfig, TranscriptResult, VideoAsset, VideoFetchResult

if TYPE_CHECKING:
    from yt_dlp import YoutubeDL


class BilibiliFetcher:
    def __init__(
        self,
        cookie: str | None = None,
        browser_cookie_source: BrowserCookieConfig | None = None,
    ) -> None:
        self._cookie = cookie
        self._browser_cookie_source = browser_cookie_source

    def _base_opts(self, workdir: Path) -> dict:
        opts = {
            "quiet": True,
            "no_warnings": True,
            "paths": {"home": str(workdir)},
            "outtmpl": {"default": "%(title)s [%(id)s].%(ext)s"},
            "restrictfilenames": False,
        }
        if self._browser_cookie_source is not None:
            opts["cookiesfrombrowser"] = self._browser_cookie_source.as_yt_dlp_option()
        elif self._cookie:
            opts["http_headers"] = {"Cookie": self._cookie}
        return opts

    def _info_opts(self, workdir: Path) -> dict:
        opts = self._base_opts(workdir)
        opts.update(
            {
                "skip_download": True,
                "writesubtitles": True,
                "subtitleslangs": ["ai-zh", "zh-CN", "zh-Hans", "zh", "all"],
            }
        )
        return opts

    @staticmethod
    def _youtube_dl() -> type["YoutubeDL"]:
        from yt_dlp import YoutubeDL

        return YoutubeDL

    def extract_info(self, url: str) -> dict:
        with tempfile.TemporaryDirectory(prefix="binote-info-") as tmpdir:
            with self._youtube_dl()(self._info_opts(Path(tmpdir))) as ydl:
                return ydl.extract_info(url, download=False)

    def download_audio(self, url: str, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        opts = self._base_opts(output_dir)
        opts.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [],
            }
        )
        with self._youtube_dl()(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = Path(ydl.prepare_filename(info))
            if path.exists():
                return path
            requested = info.get("requested_downloads") or []
            if requested:
                candidate = Path(requested[0]["filepath"])
                if candidate.exists():
                    return candidate
            raise FileNotFoundError("yt-dlp completed but audio file was not found.")

    def _prepare_cache_dir(self, cache_root: Path, video_id: str) -> Path:
        cache_dir = cache_root / video_id
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir

    @staticmethod
    def _subtitle_priority(language: str) -> tuple[int, str]:
        normalized = language.lower()
        if normalized == "ai-zh":
            return (0, normalized)
        if normalized in {"zh-cn", "zh-hans", "zh"}:
            return (1, normalized)
        if normalized.startswith("zh"):
            return (2, normalized)
        return (9, normalized)

    @staticmethod
    def _srt_to_text(srt_content: str) -> str:
        lines: list[str] = []
        for raw_line in srt_content.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.isdigit():
                continue
            if "-->" in line:
                continue
            lines.append(line)
        return re.sub(r"\s+", " ", "\n".join(lines)).strip()

    def extract_transcript_from_subtitles(self, info: dict) -> TranscriptResult | None:
        subtitles = info.get("subtitles") or {}
        candidates = sorted(subtitles.items(), key=lambda item: self._subtitle_priority(item[0]))
        for language, entries in candidates:
            for entry in entries or []:
                if entry.get("ext") != "srt":
                    continue
                data = entry.get("data")
                if not data:
                    continue
                text = self._srt_to_text(data)
                if not text:
                    continue
                return TranscriptResult(text=text, source=f"subtitle:{language}")
        return None

    def _write_metadata(self, cache_dir: Path, info: dict) -> Path:
        metadata_path = cache_dir / "metadata.json"
        metadata = {
            "id": info.get("id"),
            "title": info.get("title"),
            "url": info.get("webpage_url"),
            "uploader": info.get("uploader"),
            "duration": info.get("duration"),
            "subtitles": list((info.get("subtitles") or {}).keys()),
            "automatic_captions": list((info.get("automatic_captions") or {}).keys()),
        }
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        return metadata_path

    def fetch_video_asset(self, url: str, cache_root: Path) -> VideoFetchResult:
        info = self.extract_info(url)
        cache_dir = self._prepare_cache_dir(cache_root, info["id"])
        subtitle_transcript = self.extract_transcript_from_subtitles(info)
        audio_path = None if subtitle_transcript is not None else self.download_audio(url, cache_dir)
        metadata_path = self._write_metadata(cache_dir, info)
        return VideoFetchResult(
            asset=VideoAsset(
                video_id=info["id"],
                title=info["title"],
                url=info.get("webpage_url") or url,
                uploader=info.get("uploader"),
                duration=info.get("duration"),
                audio_path=audio_path,
                metadata_path=metadata_path,
            ),
            transcript=subtitle_transcript,
        )
