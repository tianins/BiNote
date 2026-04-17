from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BrowserCookieConfig:
    browser: str
    profile: str | None = None
    keyring: str | None = None
    container: str | None = None

    def as_yt_dlp_option(self) -> tuple[str, str | None, str | None, str | None]:
        return (self.browser, self.profile, self.keyring, self.container)


@dataclass(frozen=True)
class TranscriptResult:
    text: str
    source: str
    transcription_id: str | None = None


@dataclass(frozen=True)
class LarkUser:
    open_id: str
    name: str


@dataclass(frozen=True)
class LarkDocument:
    title: str
    url: str
    token: str


@dataclass(frozen=True)
class VideoAsset:
    video_id: str
    title: str
    url: str
    uploader: str | None
    duration: float | None
    audio_path: Path | None
    metadata_path: Path


@dataclass(frozen=True)
class VideoFetchResult:
    asset: VideoAsset
    transcript: TranscriptResult | None


@dataclass(frozen=True)
class TranscriptionArtifacts:
    video_id: str
    cache_dir: Path
    transcript_path: Path
    summary_path: Path
    metadata_path: Path
    summary: str
    document: LarkDocument | None = None
    warning: str | None = None
