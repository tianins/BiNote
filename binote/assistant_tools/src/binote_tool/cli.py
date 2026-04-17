from __future__ import annotations

from pathlib import Path

import click

from .config import load_settings
from .workflow import process_bilibili_video, process_local_audio


@click.group()
def main() -> None:
    """BiNote helper scripts."""


@main.command("transcribe-local")
@click.option("--audio-path", type=click.Path(path_type=Path, exists=True, dir_okay=False), required=True)
@click.option("--title", type=str, required=True)
@click.option("--source-url", type=str, default=None)
@click.option("--dry-run", is_flag=True, default=False)
def transcribe_local(audio_path: Path, title: str, source_url: str | None, dry_run: bool) -> None:
    settings = load_settings()
    document, summary, warning = process_local_audio(
        audio_path=audio_path,
        title=title,
        source_url=source_url,
        settings=settings,
        dry_run=dry_run,
    )
    if document is not None:
        click.echo(f"doc_url={document.url}")
    else:
        click.echo("doc_url=<dry-run>")
    click.echo(f"summary={summary}")
    if warning:
        click.echo(f"warning={warning}")


@main.command("transcribe-video")
@click.option("--video-url", type=str, required=True)
@click.option("--dry-run", is_flag=True, default=False)
def transcribe_video(video_url: str, dry_run: bool) -> None:
    settings = load_settings()
    result = process_bilibili_video(
        video_url=video_url,
        settings=settings,
        dry_run=dry_run,
    )
    click.echo("doc_url=<not-created>")
    click.echo(f"video_id={result.video_id}")
    click.echo(f"cache_dir={result.cache_dir}")
    click.echo(f"transcript_path={result.transcript_path}")
    click.echo(f"summary_path={result.summary_path}")
    click.echo(f"metadata_path={result.metadata_path}")
    click.echo(f"summary={result.summary}")
    if result.warning:
        click.echo(f"warning={result.warning}")


if __name__ == "__main__":
    main()
