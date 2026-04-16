# Assistant Tools

The deterministic helper scripts live in `assistant_tools/`.

After this skill is installed, the typical local path will be similar to:

```bash
~/.codex/skills/binote/assistant_tools
```

## First Run

```bash
cd assistant_tools
cp .env.example .env
uv sync
```

Then fill `.env` with the required local secrets and login configuration.

## Main Command

```bash
cd assistant_tools
BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring \
uv run binote-tool transcribe-video --video-url '<BILIBILI_URL>'
```

## Outputs

Generated outputs are written under:

```bash
assistant_tools/cache/<BV_ID>/
```

Typical files:

- `metadata.json`
- `transcript.txt`
- `summary.md`
- downloaded audio file when ASR fallback is used

The skill should read `transcript.txt` from disk instead of copying giant transcript blocks into prompt context.
