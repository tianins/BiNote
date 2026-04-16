from binote_tool.summary import build_doc_markdown, build_summary


def test_build_summary_truncates_text() -> None:
    text = "a" * 400
    assert build_summary(text, max_chars=20) == ("a" * 17) + "..."


def test_build_doc_markdown_contains_sections() -> None:
    markdown = build_doc_markdown(
        title="Title",
        source_url="https://example.com",
        summary="Summary",
        transcript="Transcript",
    )
    assert "# Title" in markdown
    assert "## 摘要" in markdown
    assert "## 全文" in markdown
