# BiNote

BiNote is a small skill and helper tool for turning a single Bilibili video into local transcript artifacts, then letting an agent organize the final Feishu document.

## Version

Current planned release: `0.2.0`

## What Changed In 0.2

- `transcribe-video` now focuses on transcription and cache generation
- the CLI returns structured artifact paths for downstream agent workflows
- final Feishu document writing is handled by the agent, not by the transcription helper
- the skill instructions now match the actual helper behavior and environment loading rules

## Repository Layout

- `binote/SKILL.md`: skill instructions
- `binote/references/`: setup notes
- `binote/assistant_tools/`: Python helper package

## Helper Usage

```bash
cd binote/assistant_tools
uv sync
BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring \
uv run binote-tool transcribe-video --video-url '<BILIBILI_URL>'
```

The command writes transcript artifacts to `binote/assistant_tools/cache/<BV_ID>/` and prints structured output such as:

- `video_id`
- `cache_dir`
- `transcript_path`
- `summary_path`
- `metadata_path`

## Environment

Put required variables in either:

- `binote/assistant_tools/.env`
- `binote/.env`

Required keys:

- `SONIOX_API_KEY`
- `BILIBILI_COOKIES_FROM_BROWSER=chrome`
- `BILIBILI_BROWSER_KEYRING=gnomekeyring`

## Validation

```bash
cd binote/assistant_tools
uv run pytest
```
