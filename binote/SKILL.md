---
name: binote
description: Transcribe a single Bilibili video into local artifacts, then let the agent read the saved transcript and manually organize the final Feishu document for the user's extraction task such as travel routes, product specs, cooking steps, tables, or themed summaries.
---

# BiNote

Use this skill when the user gives a single normal Bilibili video URL and wants the content transformed into a Feishu deliverable.

This skill is not a fixed summarizer. The helper tool is only responsible for transcript generation and cache artifacts. The agent is responsible for reading the transcript, organizing the requested content, and delivering the final result as a Feishu document.

This skill's job is to:

- get the transcript from subtitle-first / ASR-fallback tooling
- read the saved transcript file from disk
- organize the final Feishu document body around the user's task
- attach the original transcript file to the Feishu doc
- send the final doc link to the user after the agent has organized the content

Do not stop at local transcript generation. No matter what the user's extraction task is, the task is only complete after the agent has:

- organized the requested content into a Feishu document
- attached the raw video transcript as a file
- sent the resulting Feishu doc link to the user

## Before You Start

Read [references/lark-cli-setup.md](references/lark-cli-setup.md) if `lark-cli` is not already installed and authenticated on the machine.

Use the helper scripts under [assistant_tools](assistant_tools). They are the deterministic part of the workflow. Do not reimplement video download or ASR logic in the prompt.

Read [references/assistant-tools.md](references/assistant-tools.md) when you need the exact local setup and runtime path conventions after this skill is installed.

## Preconditions

Before running the toolchain, confirm these local requirements are satisfied:

- `uv` is installed
- `lark-cli` is installed and authenticated
- `assistant_tools/.env` or `binote/.env` contains:
  - `SONIOX_API_KEY`
  - `BILIBILI_COOKIES_FROM_BROWSER=chrome`
  - `BILIBILI_BROWSER_KEYRING=gnomekeyring`
- the user is already logged into Bilibili in local Chrome

Run these checks before executing the workflow:

- `lark-cli doctor`
- `lark-cli auth status`

If any of these are missing, stop and ask the user to complete the setup first.

## Workflow

1. Understand the user's real output goal.
2. Run the local helper script to generate transcript artifacts:
   - `cd assistant_tools`
   - `uv sync`
   - `BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring uv run binote-tool transcribe-video --video-url '<URL>'`
3. Read the structured CLI output and locate the generated cache directory for that BV id.
4. Read the saved `transcript.txt` file from disk.
5. Reorganize the Feishu doc body for the user's actual task.
6. Use `lark-cli` to create the final Feishu document, attach the raw transcript file, and send the doc link to the user.
7. Treat the task as incomplete until the Feishu document has been delivered to the user.

## Output Rules

The Feishu doc must always contain:

- a clear title
- the original Bilibili URL
- a short line stating what this document is organizing
- a structured body tailored to the user's request
- the raw transcript as an attachment

This is mandatory for every task shape. Even if the user only asks for a route summary, a table, a checklist, or a themed extraction, the final deliverable must still be a Feishu document sent to the user, with the raw transcript attached.

The final wording should stay close to the video content when possible:

- prefer concrete route details, place names, prices, and cautions from the transcript
- avoid generic AI-sounding filler sentences
- do not use emoji or decorative markdown icons in the doc body

The body format is task-dependent:

- product specs, configurations, dimensions, prices, comparisons:
  - prefer tables
- steps, recipes, workflows, assembly, tutorials:
  - prefer numbered procedures
- places, scenic spots, shops, routes, region-specific info:
  - prefer structured lists or tables with useful columns
- viewpoints, claims, evidence, topic summaries:
  - prefer themed sections

Do not default to a generic summary if the user asked for a more specific extraction task.

## Transcript Handling

Always read the transcript from the saved local file.

Do not rely on the full transcript being pasted into prompt context.

Do not flood the final Feishu doc body with the full raw transcript.

The transcript file is the source of truth and should remain attached for traceability.

The attachment is mandatory. Do not omit it even when the final document body is already concise.

## Tooling Notes

The helper script behavior is:

- subtitle first
- Soniox ASR fallback
- write cache artifacts
- print structured output including `video_id`, `cache_dir`, `transcript_path`, `summary_path`, and `metadata_path`

The relevant command is:

```bash
cd assistant_tools
uv sync
BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring \
uv run binote-tool transcribe-video --video-url '<BILIBILI_URL>'
```

Typical output fields:

- `video_id`
- `cache_dir`
- `transcript_path`
- `summary_path`
- `metadata_path`
- `summary`

## Failure Handling

If something fails:

- report the exact failing stage
- do not pretend the Feishu doc was sent
- keep and report any local transcript or cache files that were successfully produced
- explicitly state that the task is not complete until the Feishu doc is created, the transcript is attached, and the link is delivered

Common failure points:

- `lark-cli` missing or not authenticated
- Bilibili login state unavailable
- subtitle unavailable and ASR also fails
- the transcript cache exists but the agent failed to produce the final Feishu doc

## Style Constraints

- keep the Feishu doc visually clean and formal
- do not use emoji decoration in the doc body
- prefer headings, spacing, tables, and numbered lists over chatty prose
- do not fabricate missing details
