from __future__ import annotations

from pathlib import Path

from soniox import SonioxClient
from soniox.types import CreateTranscriptionConfig

from .models import TranscriptResult


class SonioxTranscriber:
    def __init__(self, api_key: str) -> None:
        self._client = SonioxClient(api_key=api_key)

    def transcribe_file(
        self,
        audio_path: Path,
        language_hints: list[str] | None = None,
    ) -> TranscriptResult:
        uploaded_file = self._client.files.upload(audio_path)
        config = CreateTranscriptionConfig(
            model="stt-async-v4",
            language_hints=language_hints or ["zh"],
            enable_speaker_diarization=True,
            enable_language_identification=True,
        )
        transcription = self._client.stt.create(config=config, file_id=uploaded_file.id)
        try:
            self._client.stt.wait(transcription.id)
            transcript = self._client.stt.get_transcript(transcription.id)
            return TranscriptResult(
                text=transcript.text.strip(),
                source="soniox",
                transcription_id=transcription.id,
            )
        finally:
            self._client.stt.delete_if_exists(transcription.id)
            self._client.files.delete_if_exists(uploaded_file.id)
