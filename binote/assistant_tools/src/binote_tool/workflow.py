from __future__ import annotations

from pathlib import Path
import json

from .config import Settings
from .lark_cli import LarkCLI, LarkCLIError
from .models import LarkDocument
from .soniox_client import SonioxTranscriber
from .summary import build_doc_markdown, build_summary
from .video import BilibiliFetcher


def _write_cache_files(cache_dir: Path, transcript_text: str, summary_text: str) -> tuple[Path, Path]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    transcript_path = cache_dir / "transcript.txt"
    summary_path = cache_dir / "summary.md"
    transcript_path.write_text(transcript_text, encoding="utf-8")
    summary_path.write_text(summary_text, encoding="utf-8")
    return transcript_path, summary_path


def process_local_audio(
    audio_path: Path,
    title: str,
    source_url: str | None,
    settings: Settings,
    dry_run: bool = False,
) -> tuple[LarkDocument | None, str, str | None]:
    transcript = SonioxTranscriber(settings.soniox_api_key).transcribe_file(audio_path)
    summary = build_summary(transcript.text)
    markdown = build_doc_markdown(title=title, source_url=source_url, summary=summary, transcript=transcript.text)
    cache_dir = settings.cache_dir / audio_path.stem
    transcript_path, _ = _write_cache_files(cache_dir, transcript.text, summary)

    if dry_run:
        preview_path = Path(__file__).resolve().parents[1].parents[1] / "tmp" / "preview_doc.md"
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        preview_path.write_text(markdown, encoding="utf-8")
        return None, summary, None

    lark = LarkCLI(profile=settings.lark_profile)
    self_user = lark.get_self_user()
    document = lark.create_doc(title=title, markdown=markdown)
    lark.insert_file_into_doc(document.token, transcript_path)
    message = f"{title}\n{summary}\n{document.url}"
    warning: str | None = None
    try:
        lark.send_direct_message(self_user.open_id, message)
    except LarkCLIError as exc:
        warning = str(exc)
    return document, summary, warning


def process_bilibili_video(
    video_url: str,
    settings: Settings,
    dry_run: bool = False,
) -> tuple[LarkDocument | None, str, str | None]:
    fetcher = BilibiliFetcher(
        cookie=settings.bilibili_cookie,
        browser_cookie_source=settings.bilibili_browser_cookie_source,
    )
    fetch_result = fetcher.fetch_video_asset(video_url, settings.cache_dir)
    asset = fetch_result.asset
    transcript = fetch_result.transcript
    if transcript is None:
        if asset.audio_path is None:
            raise ValueError("Missing audio path for ASR fallback.")
        transcript = SonioxTranscriber(settings.soniox_api_key).transcribe_file(asset.audio_path)
    summary = build_summary(transcript.text)
    cache_dir = settings.cache_dir / asset.video_id
    transcript_path, summary_path = _write_cache_files(cache_dir, transcript.text, summary)

    if asset.metadata_path.exists():
        metadata = json.loads(asset.metadata_path.read_text(encoding="utf-8"))
        metadata["transcript_source"] = transcript.source
        metadata["transcript_path"] = str(transcript_path)
        metadata["summary_path"] = str(summary_path)
        asset.metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    markdown = build_doc_markdown(
        title=asset.title,
        source_url=asset.url,
        summary=summary,
        transcript=transcript.text,
    )

    if dry_run:
        preview_path = Path(__file__).resolve().parents[1].parents[1] / "tmp" / "preview_doc.md"
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        preview_path.write_text(markdown, encoding="utf-8")
        return None, summary, None

    lark = LarkCLI(profile=settings.lark_profile)
    self_user = lark.get_self_user()
    document = lark.create_doc(title=asset.title, markdown=markdown)
    lark.insert_file_into_doc(document.token, transcript_path)
    warning: str | None = None
    try:
        lark.send_direct_message(self_user.open_id, f"{asset.title}\n{summary}\n{document.url}")
    except LarkCLIError as exc:
        warning = str(exc)
    return document, summary, warning
