from __future__ import annotations


def build_summary(text: str, max_chars: int = 280) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= max_chars:
        return normalized
    return normalized[: max_chars - 3].rstrip() + "..."


def build_doc_markdown(title: str, source_url: str | None, summary: str, transcript: str) -> str:
    lines = [f"# {title}", ""]
    if source_url:
        lines.extend(["## 原始链接", source_url, ""])
    lines.extend(
        [
            "## 摘要",
            summary or "暂无摘要",
            "",
            "## 全文",
            transcript or "暂无正文",
            "",
        ]
    )
    return "\n".join(lines)
