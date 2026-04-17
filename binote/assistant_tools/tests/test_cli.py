from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import sys
import types

from click.testing import CliRunner

soniox_module = types.ModuleType("soniox")
soniox_module.SonioxClient = object
soniox_types_module = types.ModuleType("soniox.types")
soniox_types_module.CreateTranscriptionConfig = object
sys.modules.setdefault("soniox", soniox_module)
sys.modules.setdefault("soniox.types", soniox_types_module)

from binote_tool.cli import main


def test_transcribe_video_prints_structured_artifact_paths(monkeypatch, tmp_path: Path) -> None:
    transcript_path = tmp_path / "transcript.txt"
    summary_path = tmp_path / "summary.md"
    metadata_path = tmp_path / "metadata.json"
    transcript_path.write_text("转录内容", encoding="utf-8")
    summary_path.write_text("摘要内容", encoding="utf-8")
    metadata_path.write_text("{}", encoding="utf-8")

    fake_result = SimpleNamespace(
        document=None,
        summary="摘要内容",
        warning=None,
        video_id="BV-test",
        cache_dir=tmp_path,
        transcript_path=transcript_path,
        summary_path=summary_path,
        metadata_path=metadata_path,
    )

    monkeypatch.setattr("binote_tool.cli.load_settings", lambda: object())
    monkeypatch.setattr("binote_tool.cli.process_bilibili_video", lambda video_url, settings, dry_run=False: fake_result)

    runner = CliRunner()
    result = runner.invoke(main, ["transcribe-video", "--video-url", "https://example.com/video"])

    assert result.exit_code == 0
    assert "doc_url=<not-created>" in result.output
    assert "video_id=BV-test" in result.output
    assert f"cache_dir={tmp_path}" in result.output
    assert f"transcript_path={transcript_path}" in result.output
    assert f"summary_path={summary_path}" in result.output
    assert f"metadata_path={metadata_path}" in result.output
