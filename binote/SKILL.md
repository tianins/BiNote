---
name: binote
description: Transcribe a single Bilibili video, create a Feishu document, attach the full transcript as a file, and structure the document body according to the user's actual extraction task such as travel spots, product specs, cooking steps, tables, or themed summaries. Use when the user wants Bilibili content turned into a Feishu doc rather than only a plain transcript.
---

# BiNote

Use this skill when the user gives a single normal Bilibili video URL and wants the content transformed into a Feishu deliverable.

This skill is not a fixed summarizer. Its job is to:

- get the transcript from subtitle-first / ASR-fallback tooling
- read the saved transcript file from disk
- organize the final Feishu document body around the user's task
- attach the original transcript file to the Feishu doc
- send the doc link to the user

## Before You Start

Read [references/lark-cli-setup.md](references/lark-cli-setup.md) if `lark-cli` is not already installed and authenticated on the machine.

Use the helper scripts under [assistant_tools](assistant_tools). They are the deterministic part of the workflow. Do not reimplement video download, ASR, or Feishu upload logic in the prompt.

Read [references/assistant-tools.md](references/assistant-tools.md) when you need the exact local setup and runtime path conventions after this skill is installed.

## Preconditions

Before running the toolchain, confirm these local requirements are satisfied:

- `uv` is installed
- `lark-cli` is installed and authenticated
- the root `.env` contains:
  - `SONIOX_API_KEY`
  - `BILIBILI_COOKIES_FROM_BROWSER=chrome`
  - `BILIBILI_BROWSER_KEYRING=gnomekeyring`
- the user is already logged into Bilibili in local Chrome

If any of these are missing, stop and ask the user to complete the setup first.

## Workflow

1. Understand the user's real output goal.
2. Run the local helper script to generate the transcript and Feishu doc draft:
   - `cd assistant_tools`
   - `uv sync`
   - `BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring uv run binote-tool transcribe-video --video-url '<URL>'`
3. Locate the generated cache directory for that BV id.
4. Read the saved `transcript.txt` file from disk.
5. Reorganize the Feishu doc body for the user's actual task.
6. Keep the full raw transcript as an attachment, not as a giant body dump.

## Output Rules

The Feishu doc must always contain:

- a clear title
- the original Bilibili URL
- a short line stating what this document is organizing
- a structured body tailored to the user's request
- the raw transcript as an attachment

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

## Tooling Notes

The helper script behavior is:

- subtitle first
- Soniox ASR fallback
- create Feishu doc
- attach transcript file
- send the doc link to the authenticated user's private chat

The relevant command is:

```bash
cd assistant_tools
uv sync
BILIBILI_COOKIES_FROM_BROWSER=chrome BILIBILI_BROWSER_KEYRING=gnomekeyring \
uv run binote-tool transcribe-video --video-url '<BILIBILI_URL>'
```

## Failure Handling

If something fails:

- report the exact failing stage
- do not pretend the Feishu doc was sent
- keep and report any local transcript or cache files that were successfully produced

Common failure points:

- `lark-cli` missing or not authenticated
- Bilibili login state unavailable
- subtitle unavailable and ASR also fails
- Feishu doc creation or message send failure

## Style Constraints

- keep the Feishu doc visually clean and formal
- do not use emoji decoration in the doc body
- prefer headings, spacing, tables, and numbered lists over chatty prose
- do not fabricate missing details
