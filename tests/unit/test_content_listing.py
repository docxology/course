"""Check the content service's search and pagination contracts."""

from uuid import uuid4

import pytest

from curriculum.content.content import ContentService
from curriculum.core.content import ContentFormat, ContentStatus, ContentType

pytestmark = pytest.mark.unit


def test_search_filters_all_matches_before_pagination(content_service: ContentService) -> None:
    """Listing counts all eligible rows while standalone search keeps its limit."""
    author = uuid4()
    records = [
        content_service.create_content(
            f"Unit {i}", ContentType.LESSON, ContentFormat.MARKDOWN, author
        )
        for i in range(24)
    ]
    records[0].status = ContentStatus.APPROVED
    content_service.delete_content(records[1].id)
    assert len(content_service.search_content("unit")) == 20
    assert content_service.search_content("unit", limit=2) == [records[0], records[2]]

    page = content_service.list_content(
        search="UNIT",
        status=ContentStatus.DRAFT,
        author_id=author,
        visible=lambda row: row.id != records[2].id,
        page=2,
        page_size=20,
    )
    assert page.items == records[23:]
    assert (page.total, page.total_pages, page.page, page.page_size) == (21, 2, 2, 20)
