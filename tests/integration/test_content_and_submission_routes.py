"""Exercise content and assessment contracts through FastAPI with isolated stores."""

from collections.abc import Iterator
from datetime import timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from curriculum.content.content import ContentService
from curriculum.core.assessment import QuestionType
from curriculum.core.content import ContentFormat, ContentStatus, ContentType
from curriculum.core.user import User
from curriculum.learning.assessment import AssessmentService
from curriculum.routes import assessments, content
from curriculum.routes.dependencies import get_current_user, get_optional_current_user
from curriculum.routes.main import app

pytestmark = pytest.mark.integration


@pytest.fixture
def client(
    monkeypatch: pytest.MonkeyPatch,
    sample_user: User,
    assessment_service: AssessmentService,
    content_service: ContentService,
) -> Iterator[TestClient]:
    """Use fresh stores and a real learner without changing optional public reads."""
    monkeypatch.setattr(content, "content_service", content_service)
    monkeypatch.setattr(assessments, "assessment_service", assessment_service)
    monkeypatch.setitem(app.dependency_overrides, get_current_user, lambda: sample_user)
    with TestClient(app) as test_client:
        yield test_client


def test_tags_replace_clear_and_preserve(
    client: TestClient, content_service: ContentService, sample_user: User
) -> None:
    """A provided list replaces every old tag and an omitted field preserves tags."""
    item = content_service.create_content(
        "Lesson", ContentType.LESSON, ContentFormat.MARKDOWN, sample_user.id
    )
    for tag in ("a", "b", "c", "d"):
        content_service.add_tag(item.id, tag)
    url = f"/api/v1/content/{item.id}"
    for payload, expected in [
        ({"tags": ["new", "a", "new"]}, ["new", "a"]),
        ({"title": "Updated"}, ["new", "a"]),
        ({"tags": None}, ["new", "a"]),
        ({"tags": []}, []),
    ]:
        response = client.put(url, json=payload)
        assert response.status_code == 200
        assert response.json()["tags"] == item.tags == expected


def test_search_pages_after_visibility_author_and_status_filters(
    client: TestClient,
    content_service: ContentService,
    sample_instructor: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Include title, description and tag hits beyond the first twenty matches."""
    author = sample_instructor.id
    other = uuid4()
    draft = content_service.create_content(
        "Match", ContentType.LESSON, ContentFormat.MARKDOWN, author
    )
    excluded = content_service.create_content(
        "Match", ContentType.LESSON, ContentFormat.MARKDOWN, other
    )
    excluded.status = ContentStatus.PUBLISHED
    ids = []
    for i in range(23):
        item = content_service.create_content(
            "Match" if i < 21 else "Lesson",
            ContentType.LESSON,
            ContentFormat.MARKDOWN,
            author,
            description="A match" if i == 21 else None,
        )
        if i == 22:
            content_service.add_tag(item.id, "MATCH")
        item.status = ContentStatus.PUBLISHED
        ids.append(str(item.id))

    url = "/api/v1/content/"
    params = {"search": "match", "author_id": str(author), "page_size": 21}
    for page in (1, 2, 3):
        response = client.get(url, params={**params, "page": page})
        assert response.status_code == 200
        data = response.json()
        assert (data["total"], data["total_pages"]) == (23, 2)
        assert (data["page"], data["page_size"]) == (page, 21)
        assert [row["id"] for row in data["items"]] == ids[(page - 1) * 21 : page * 21]

    drafts = {**params, "status": "draft"}
    assert client.get(url, params=drafts).json()["total"] == 0
    monkeypatch.setitem(
        app.dependency_overrides, get_optional_current_user, lambda: sample_instructor
    )
    result = client.get(url, params=drafts).json()
    assert result["total"] == 1
    assert [row["id"] for row in result["items"]] == [str(draft.id)]


def test_search_lets_an_ordinary_author_find_only_their_own_drafts(
    client: TestClient,
    content_service: ContentService,
    sample_user: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Another author's draft must stay out of both the page and the total."""
    content_service.create_content("Match", ContentType.LESSON, ContentFormat.MARKDOWN, uuid4())
    own = content_service.create_content(
        "Match", ContentType.LESSON, ContentFormat.MARKDOWN, sample_user.id
    )
    monkeypatch.setitem(app.dependency_overrides, get_optional_current_user, lambda: sample_user)
    response = client.get(
        "/api/v1/content/", params={"search": "match", "status": "draft", "page_size": 1}
    )
    assert response.status_code == 200
    result = response.json()
    assert result["total"] == result["total_pages"] == 1
    assert [row["id"] for row in result["items"]] == [str(own.id)]


@pytest.mark.parametrize("expired", [False, True])
def test_closed_attempt_conflicts_leave_the_record_unchanged(
    client: TestClient, assessment_service: AssessmentService, expired: bool
) -> None:
    """Both writes must stop before grading a closed or out-of-time attempt."""
    quiz = assessment_service.create_assessment("Review", time_limit=1)
    question = assessment_service.create_question(
        "Check", "True?", QuestionType.TRUE_FALSE, 1, True
    )
    assessment_service.add_question_to_assessment(quiz.id, question.id)
    start = f"/api/v1/assessments/{quiz.id}/submissions"
    response = client.post(start)
    assert response.status_code == 200
    url = f"/api/v1/assessments/submissions/{response.json()['id']}"
    answer = {"question_id": str(question.id), "answer": False}
    assert client.post(f"{url}/answers", json=answer).status_code == 200
    submission = assessment_service.get_submission(UUID(response.json()["id"]))
    assert submission is not None
    if expired:
        submission.started_at -= timedelta(minutes=2)
    else:
        assert client.post(f"{url}/submit").status_code == 200
        assert client.get(url).json()["score"] == 0
    snapshot = submission.model_dump()
    assert client.post(f"{url}/answers", json={**answer, "answer": True}).status_code == 409
    assert client.post(f"{url}/submit").status_code == 409
    assert submission.model_dump() == snapshot
    assert client.post(start).status_code == 409


@pytest.mark.parametrize("omit_answer", [True, False], ids=["omitted", "non-string"])
def test_coding_attempt_finishes_with_a_grade_even_without_text(
    client: TestClient, assessment_service: AssessmentService, omit_answer: bool
) -> None:
    """A missing or structured answer must not strand the learner's only attempt."""
    quiz = assessment_service.create_assessment("Coding")
    question = assessment_service.create_question("Code", "Example?", QuestionType.CODING, 4)
    assessment_service.add_question_to_assessment(quiz.id, question.id)
    start = f"/api/v1/assessments/{quiz.id}/submissions"
    response = client.post(start)
    assert response.status_code == 200
    submission_id = UUID(response.json()["id"])
    url = f"/api/v1/assessments/submissions/{submission_id}"
    answer = {"question_id": str(question.id), "answer": {"code": "print(1)"}}
    if not omit_answer:
        assert client.post(f"{url}/answers", json=answer).status_code == 200

    assert client.post(f"{url}/submit").status_code == 200
    result = client.get(url)
    assert result.status_code == 200
    grade = result.json()
    assert grade["submitted_at"] and grade["grading_status"] == "completed"
    assert (grade["score"], grade["max_score"], grade["percentage"]) == (0, 4, 0)
    assert grade["passed"] is False
    submission = assessment_service.get_submission(submission_id)
    assert submission is not None and submission.graded_at is not None
    assert submission.answers == ({} if omit_answer else {str(question.id): answer["answer"]})
    snapshot = submission.model_dump()
    corrected = {"question_id": str(question.id), "answer": "print(1)"}
    assert client.post(f"{url}/answers", json=corrected).status_code == 409
    assert client.post(f"{url}/submit").status_code == 409
    assert client.post(start).status_code == 409
    assert submission.model_dump() == snapshot


def test_nonpositive_time_limits_are_rejected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, sample_instructor: User
) -> None:
    """Reject invalid minute values during request validation."""
    monkeypatch.setitem(app.dependency_overrides, get_current_user, lambda: sample_instructor)
    for minutes in (-1, 0):
        response = client.post(
            "/api/v1/assessments/", json={"title": "Quiz", "time_limit": minutes}
        )
        assert response.status_code == 422
