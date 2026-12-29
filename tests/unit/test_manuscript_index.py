"""The documentation index should match the actual numbered manuscript files."""

import re
from pathlib import Path

import pytest


@pytest.mark.unit
def test_numbered_manuscript_links_match_sources() -> None:
    """Detect stale, missing and duplicate section rows after a renumbering."""
    docs = Path(__file__).resolve().parents[2] / "docs"
    index = (docs / "documentation-index.md").read_text(encoding="utf-8")
    targets = re.findall(r"\]\((manuscript/\d{2}_[^/)]+\.md)\)", index)
    sections = sorted((docs / "manuscript").glob("[0-9][0-9]_*.md"))
    assert sections
    assert targets == [section.relative_to(docs).as_posix() for section in sections]
