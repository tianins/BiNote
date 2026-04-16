from __future__ import annotations

from pathlib import Path
import subprocess

import orjson

from .models import LarkDocument, LarkUser


class LarkCLIError(RuntimeError):
    pass


class LarkCLI:
    def __init__(self, profile: str | None = None) -> None:
        self._profile = profile

    def _run(self, args: list[str], stdin_text: str | None = None, cwd: Path | None = None) -> dict:
        cmd = ["lark-cli", *args]
        if self._profile:
            cmd.extend(["--profile", self._profile])

        result = subprocess.run(
            cmd,
            input=stdin_text,
            text=True,
            capture_output=True,
            check=False,
            cwd=str(cwd) if cwd else None,
        )
        if result.returncode != 0:
            raise LarkCLIError(result.stderr.strip() or result.stdout.strip())
        if not result.stdout.strip():
            return {}
        return orjson.loads(result.stdout)

    def get_self_user(self) -> LarkUser:
        payload = self._run(["contact", "+get-user", "--as", "user"])
        data = payload.get("data") or payload
        user = data.get("user") or data
        return LarkUser(
            open_id=user["open_id"],
            name=user.get("name") or user.get("en_name") or "Unknown",
        )

    def create_doc(self, title: str, markdown: str) -> LarkDocument:
        payload = self._run(
            [
                "docs",
                "+create",
                "--as",
                "user",
                "--title",
                title,
                "--markdown",
                "-",
            ],
            stdin_text=markdown,
        )
        data = payload.get("data") or payload
        return LarkDocument(
            title=title,
            url=data["doc_url"],
            token=data["doc_id"],
        )

    def update_doc(self, doc: str, markdown: str, mode: str = "replace_all") -> dict:
        return self._run(
            [
                "docs",
                "+update",
                "--as",
                "user",
                "--doc",
                doc,
                "--mode",
                mode,
                "--markdown",
                "-",
            ],
            stdin_text=markdown,
        )

    def send_direct_message(self, user_open_id: str, text: str) -> dict:
        return self._run(
            [
                "im",
                "+messages-send",
                "--as",
                "user",
                "--user-id",
                user_open_id,
                "--text",
                text,
            ]
        )

    def insert_file_into_doc(self, doc_token: str, file_path: Path) -> dict:
        target_dir = file_path.parent
        return self._run(
            [
                "docs",
                "+media-insert",
                "--as",
                "user",
                "--doc",
                doc_token,
                "--file",
                f"./{file_path.name}",
                "--type",
                "file",
            ],
            cwd=target_dir,
        )
