"""Progress timestamps and submission state transitions for the in-memory services."""

from datetime import datetime, timedelta, timezone, tzinfo
from uuid import uuid4

import pytest
from pydantic import ValidationError

from curriculum.core.assessment import Assessment, GradingStatus, QuestionType
from curriculum.learning.assessment import AssessmentService
from curriculum.learning.progress import ProgressService

pytestmark = pytest.mark.unit


def test_progress_uses_utc_and_counts_updates_per_user_and_item() -> None:
    """Repeated updates keep the first observation and use the latest report."""
    service = ProgressService()
    user, item = uuid4(), uuid4()
    before = datetime.now(timezone.utc)
    first = service.track_content_progress(user, item, 20.0, 5)
    between = datetime.now(timezone.utc)
    second = service.track_content_progress(user, item, 100.0, 25)
    after = datetime.now(timezone.utc)

    opened = datetime.fromisoformat(first["first_accessed"])
    updated = datetime.fromisoformat(second["last_updated"])
    assert opened.utcoffset() == updated.utcoffset() == timedelta(0)
    assert before <= opened <= between <= updated <= after
    assert first["first_accessed"] == first["last_updated"] == second["first_accessed"]
    assert (first["attempts"], second["attempts"]) == (1, 2)
    assert (second["completion_status"], second["time_spent"]) == ("completed", 25)
    assert service.get_content_progress(user, item) == second
    assert service.track_content_progress(uuid4(), item, 10.0, 3)["attempts"] == 1
    assert service.track_content_progress(user, uuid4(), 10.0, 3)["attempts"] == 1
    assert service.track_content_progress(user, item, 100.0, 30)["attempts"] == 3


def test_final_submission_keeps_original_answers_grade_and_timestamps() -> None:
    """Only a separately allowed attempt may receive new answers after grading."""
    service = AssessmentService()
    learner = uuid4()
    quiz = service.create_assessment("Review")
    quiz.attempts_allowed = 2
    question = service.create_question("Check", "True?", QuestionType.TRUE_FALSE, 1, True)
    service.add_question_to_assessment(quiz.id, question.id)
    first = service.start_submission(quiz.id, learner)
    assert first is not None
    assert service.submit_answer(first.id, question.id, True) is first
    open_state = first.model_dump()
    assert service.grade_submission(first.id) is None
    assert first.model_dump() == open_state
    assert service.submit_answer(first.id, question.id, False) is first
    assert service.submit_assessment(first.id) is first
    assert service.submit_answer(first.id, question.id, True) is None
    assert service.submit_assessment(first.id) is None
    assert service.grade_submission(first.id) is first
    assert first.score == 0 and first.grading_status == GradingStatus.COMPLETED

    snapshot = first.model_dump()
    assert service.submit_answer(first.id, question.id, True) is None
    assert service.submit_assessment(first.id) is None
    assert first.model_dump() == snapshot
    second = service.start_submission(quiz.id, learner)
    assert second is not None and second.attempt_number == 2
    assert service.submit_answer(second.id, question.id, True) is second
    assert service.start_submission(quiz.id, learner) is None


def test_coding_score_requires_a_string() -> None:
    """Only submitted text can earn points for matching coding keywords."""
    question = AssessmentService().create_question("Code", "Example?", QuestionType.CODING, 4)
    assert question.calculate_score(None) == 0
    assert question.calculate_score({"code": "print(1)"}) == 0
    assert question.calculate_score("def example(): return 1") == 2


def test_attempt_closes_at_the_exact_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    """Check the final editable instant and the first closed instant without waiting."""
    service = AssessmentService()
    quiz = service.create_assessment("Timed", time_limit=1)
    attempt = service.start_submission(quiz.id, uuid4())
    assert attempt is not None
    deadline = attempt.started_at + timedelta(minutes=1)
    current = deadline - timedelta(microseconds=1)

    class Clock:
        @staticmethod
        def now(tz: tzinfo) -> datetime:
            return current.astimezone(tz)

    monkeypatch.setattr("curriculum.learning.assessment.datetime", Clock)
    assert service.submit_answer(attempt.id, "one", "first") is attempt
    current = deadline
    snapshot = attempt.model_dump()
    assert service.submit_answer(attempt.id, "one", "second") is None
    assert service.submit_assessment(attempt.id) is None
    assert attempt.model_dump() == snapshot


def test_expired_attempt_is_closed_and_still_counts() -> None:
    """Backdate the start time to check the minute limit without sleeping."""
    service = AssessmentService()
    quiz = service.create_assessment("Timed", time_limit=2)
    learner = uuid4()
    submission = service.start_submission(quiz.id, learner)
    assert submission is not None
    submission.started_at -= timedelta(seconds=30)
    assert service.submit_answer(submission.id, "one", "first") is submission
    submission.started_at -= timedelta(minutes=2)
    snapshot = submission.model_dump()
    assert service.submit_answer(submission.id, "one", "second") is None
    assert service.submit_assessment(submission.id) is None
    assert submission.model_dump() == snapshot
    assert service.start_submission(quiz.id, learner) is None

    untimed = service.create_assessment("Untimed")
    open_attempt = service.start_submission(untimed.id, learner)
    assert open_attempt is not None
    open_attempt.started_at -= timedelta(days=1)
    assert service.submit_assessment(open_attempt.id) is open_attempt


@pytest.mark.parametrize("minutes", [0, -1])
def test_configured_time_limit_must_be_positive(minutes: int) -> None:
    """Omitting the limit is the explicit untimed mode."""
    with pytest.raises(ValidationError):
        Assessment(title="Review", time_limit=minutes)
