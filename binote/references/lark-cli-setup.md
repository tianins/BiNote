# Lark CLI Setup

Use this reference when the machine does not already have `lark-cli` installed and authenticated.

Official documentation:

- https://github.com/larksuite/cli/blob/main/README.zh.md

## Install

Follow the official README for the latest installation method.

After installation, verify:

```bash
lark-cli --help
```

## Authenticate

For this skill, the user-side identity flow is required because the workflow sends a private message as the authenticated user and creates Feishu docs under that user.

Minimum login example:

```bash
lark-cli auth login --scope "im:message.send_as_user"
```

Depending on local `lark-cli` behavior and later document operations, the user may also need additional scopes for docs access. If document creation or media insertion fails with permission errors, check the granted scopes first.

Useful checks:

```bash
lark-cli auth status
lark-cli contact +get-user --as user
```

## What This Skill Uses `lark-cli` For

The helper script relies on `lark-cli` to:

- get the current user info
- create a Feishu document
- insert the raw transcript file into the document as an attachment
- send the doc link to the user's private chat

## Failure Clues

Common environment problems:

- `lark-cli: command not found`
- device login not completed
- missing scopes
- wrong profile or expired auth

When these happen, finish setup first before running the BiNote helper scripts.
