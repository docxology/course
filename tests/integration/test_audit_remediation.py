"""Regression tests for security and contract audit findings."""

from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from curriculum.core.assessment import QuestionType
from curriculum.core.content import ContentFormat, ContentStatus, ContentType
from curriculum.core.user import UserRole
from curriculum.routes import assessments as assessment_routes
from curriculum.routes import content as content_routes
from curriculum.routes.dependencies import get_current_user, user_service
from curriculum.routes.main import app
from curriculum.users.user import AuthenticationService


@pytest.fixture
def client():
    """Create a test client for the application."""
    return TestClient(app)


@pytest.fixture
def override_user():
    """Override the current user dependency for the duration of a test."""
    previous = dict(app.dependency_overrides)

    def _override(user):
        app.dependency_overrides[get_current_user] = lambda: user
        return user

    yield _override
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)


def _make_user(roles):
    """Create a uniquely identified user in the shared in-memory store."""
    user, error = user_service.create_user(
        email=f"{uuid4()}@example.com",
        username=f"user{uuid4().hex[:12]}",
        full_name="Audit User",
        password="SecurePass123!",
        roles=roles,
    )
    assert error == ""
    assert user is not None
    return user


def _make_content(author_id):
    """Create a draft content record for route tests."""
    return content_routes.content_service.create_content(
        title="Original title",
        content_type=ContentType.LESSON,
        format=ContentFormat.MARKDOWN,
        author_id=author_id,
    )


@pytest.mark.integration
class TestRegistrationRoleEscalation:
    """Cover public registration role restrictions (#34)."""

    def test_public_registration_rejects_privileged_roles(self, client):
        email = f"{uuid4()}@example.com"
        response = client.post(
            "/api/v1/users/",
            json={
                "email": email,
                "username": f"user{uuid4().hex[:12]}",
                "full_name": "Anonymous",
                "password": "SecurePass123!",
                "roles": ["super_admin"],
            },
        )

        assert response.status_code == 401
        assert user_service.get_user_by_email(email) is None

    def test_public_registration_defaults_to_student(self, client):
        response = client.post(
            "/api/v1/users/",
            json={
                "email": f"{uuid4()}@example.com",
                "username": f"user{uuid4().hex[:12]}",
                "full_name": "Student",
                "password": "SecurePass123!",
            },
        )

        assert response.status_code == 200
        assert response.json()["roles"] == ["student"]

    def test_student_cannot_assign_roles(self, client):
        student = _make_user([UserRole.STUDENT])
        token = AuthenticationService(user_service).create_access_token(student.id)
        response = client.post(
            "/api/v1/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": f"{uuid4()}@example.com",
                "username": f"user{uuid4().hex[:12]}",
                "full_name": "Escalated",
                "password": "SecurePass123!",
                "roles": ["admin"],
            },
        )

        assert response.status_code == 403

    def test_admin_can_assign_roles(self, client):
        admin = _make_user([UserRole.ADMIN])
        token = AuthenticationService(user_service).create_access_token(admin.id)
        response = client.post(
            "/api/v1/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": f"{uuid4()}@example.com",
                "username": f"user{uuid4().hex[:12]}",
                "full_name": "Instructor",
                "password": "SecurePass123!",
                "roles": ["instructor"],
            },
        )

        assert response.status_code == 200
        assert response.json()["roles"] == ["instructor"]


@pytest.mark.integration
class TestContentAuthorization:
    """Cover content mutation authentication and permissions (#35, #38)."""

    def test_content_mutations_require_authentication(self, client):
        content = _make_content(uuid4())

        assert (
            client.put(f"/api/v1/content/{content.id}", json={"title": "Updated"}).status_code
            == 401
        )
        assert client.delete(f"/api/v1/content/{content.id}").status_code == 401
        assert client.post(f"/api/v1/content/{content.id}/publish").status_code == 401
        assert (
            client.post(f"/api/v1/content/{content.id}/status/internal_review").status_code == 401
        )

    def test_student_cannot_create_content(self, client, override_user):
        override_user(_make_user([UserRole.STUDENT]))
        response = client.post(
            "/api/v1/content/",
            json={
                "title": "Student lesson",
                "content_type": "lesson",
                "format": "markdown",
            },
        )

        assert response.status_code == 403

    def test_author_can_update_and_transition_content(self, client, override_user):
        instructor = _make_user([UserRole.INSTRUCTOR])
        content = _make_content(instructor.id)
        override_user(instructor)

        updated = client.put(
            f"/api/v1/content/{content.id}",
            json={"title": "Updated title"},
        )
        assert updated.status_code == 200
        assert updated.json()["title"] == "Updated title"

        transitioned = client.post(f"/api/v1/content/{content.id}/status/internal_review")
        assert transitioned.status_code == 200
        assert transitioned.json()["status"] == "internal_review"

    def test_unrelated_student_cannot_update_content(self, client, override_user):
        content = _make_content(uuid4())
        override_user(_make_user([UserRole.STUDENT]))

        response = client.put(
            f"/api/v1/content/{content.id}",
            json={"title": "Hijacked"},
        )

        assert response.status_code == 403

    def test_instructor_cannot_delete_or_publish(self, client, override_user):
        instructor = _make_user([UserRole.INSTRUCTOR])
        content = _make_content(instructor.id)
        content.status = ContentStatus.APPROVED
        override_user(instructor)

        assert client.delete(f"/api/v1/content/{content.id}").status_code == 403
        assert client.post(f"/api/v1/content/{content.id}/publish").status_code == 403
        assert client.post(f"/api/v1/content/{content.id}/status/published").status_code == 403

    def test_reviewer_can_publish_approved_content(self, client, override_user):
        reviewer = _make_user([UserRole.REVIEWER])
        content = _make_content(reviewer.id)
        content.status = ContentStatus.APPROVED
        override_user(reviewer)

        response = client.post(f"/api/v1/content/{content.id}/publish")

        assert response.status_code == 200
        assert response.json()["status"] == "published"


@pytest.mark.integration
class TestAssessmentAuthorization:
    """Cover assessment read auth and explanation visibility (#39)."""

    def _assessment_with_question(self):
        assessment = assessment_routes.assessment_service.create_assessment(title="Audit Quiz")
        question = assessment_routes.assessment_service.create_question(
            title="Question",
            question_text="Pick one",
            question_type=QuestionType.MULTIPLE_CHOICE,
            points=1.0,
            correct_answer="a",
            options=[{"id": "a", "text": "Option A"}],
        )
        question.answer_explanation = "Option A is correct."
        assessment_routes.assessment_service.add_question_to_assessment(assessment.id, question.id)
        return assessment

    def test_assessment_reads_require_authentication(self, client):
        assessment = self._assessment_with_question()

        assert client.get(f"/api/v1/assessments/{assessment.id}").status_code == 401
        assert client.get(f"/api/v1/assessments/{assessment.id}/questions").status_code == 401
        assert client.get(f"/api/v1/assessments/{assessment.id}/statistics").status_code == 401

    def test_question_explanations_only_for_graders(self, client, override_user):
        assessment = self._assessment_with_question()

        override_user(_make_user([UserRole.STUDENT]))
        student_response = client.get(f"/api/v1/assessments/{assessment.id}/questions")
        assert student_response.status_code == 200
        assert student_response.json()[0]["explanation"] is None

        override_user(_make_user([UserRole.INSTRUCTOR]))
        grader_response = client.get(f"/api/v1/assessments/{assessment.id}/questions")
        assert grader_response.status_code == 200
        assert grader_response.json()[0]["explanation"] == "Option A is correct."

    def test_statistics_requires_grade_permission(self, client, override_user):
        assessment = self._assessment_with_question()

        override_user(_make_user([UserRole.STUDENT]))
        assert client.get(f"/api/v1/assessments/{assessment.id}/statistics").status_code == 403

        override_user(_make_user([UserRole.INSTRUCTOR]))
        assert client.get(f"/api/v1/assessments/{assessment.id}/statistics").status_code == 200


@pytest.mark.integration
class TestCredentialsInBody:
    """Cover credential-bearing request models (#37)."""

    def test_change_password_requires_json_body(self, client, override_user):
        user = _make_user([UserRole.STUDENT])
        override_user(user)
        url = f"/api/v1/users/{user.id}/change-password"

        query_only = client.post(
            url,
            params={
                "current_password": "SecurePass123!",
                "new_password": "UpdatedPass123!",
            },
        )
        assert query_only.status_code == 422

        response = client.post(
            url,
            json={
                "current_password": "SecurePass123!",
                "new_password": "UpdatedPass123!",
            },
        )
        assert response.status_code == 200
        assert user_service.verify_password(user.id, "UpdatedPass123!")

    def test_change_password_validates_new_password(self, client, override_user):
        user = _make_user([UserRole.STUDENT])
        override_user(user)

        response = client.post(
            f"/api/v1/users/{user.id}/change-password",
            json={"current_password": "SecurePass123!", "new_password": "weak"},
        )

        assert response.status_code == 400
        assert user_service.verify_password(user.id, "SecurePass123!")


def _auth_headers(user):
    """Return bearer headers for a user in the shared in-memory store."""
    token = AuthenticationService(user_service).create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.integration
class TestUserLookupAuthorization:
    """Cover user lookup authentication and authorization (#41)."""

    def test_user_lookup_requires_authentication(self, client):
        user = _make_user([UserRole.STUDENT])

        assert client.get(f"/api/v1/users/{user.id}").status_code == 401

    def test_user_lookup_rejects_other_users_without_permission(self, client):
        target = _make_user([UserRole.STUDENT])
        caller = _make_user([UserRole.STUDENT])

        response = client.get(f"/api/v1/users/{target.id}", headers=_auth_headers(caller))

        assert response.status_code == 403

    def test_user_lookup_allows_self_and_privileged_callers(self, client):
        target = _make_user([UserRole.STUDENT])
        reader = _make_user([UserRole.ADMIN])

        assert (
            client.get(f"/api/v1/users/{target.id}", headers=_auth_headers(target)).status_code
            == 200
        )
        assert (
            client.get(f"/api/v1/users/{target.id}", headers=_auth_headers(reader)).status_code
            == 200
        )


@pytest.mark.integration
class TestContentVisibility:
    """Cover content visibility rules for drafts and deleted items (#44)."""

    def test_anonymous_list_excludes_drafts(self, client):
        author = _make_user([UserRole.INSTRUCTOR])
        draft = _make_content(author.id)
        published = _make_content(author.id)
        published.status = ContentStatus.PUBLISHED

        response = client.get("/api/v1/content/")
        ids = {item["id"] for item in response.json()["items"]}

        assert response.status_code == 200
        assert str(draft.id) not in ids
        assert str(published.id) in ids

    def test_anonymous_get_hides_drafts_and_deleted_content(self, client):
        author = _make_user([UserRole.INSTRUCTOR])
        draft = _make_content(author.id)
        deleted = _make_content(author.id)
        deleted.status = ContentStatus.PUBLISHED
        content_routes.content_service.delete_content(deleted.id)

        for content_id in (draft.id, deleted.id):
            assert client.get(f"/api/v1/content/{content_id}").status_code == 404
            assert client.get(f"/api/v1/content/{content_id}/render").status_code == 404
            assert client.get(f"/api/v1/content/{content_id}/versions").status_code == 404
            assert client.get(f"/api/v1/content/{content_id}/children").status_code == 404

    def test_author_can_read_draft(self, client):
        author = _make_user([UserRole.INSTRUCTOR])
        draft = _make_content(author.id)
        headers = _auth_headers(author)

        assert client.get(f"/api/v1/content/{draft.id}", headers=headers).status_code == 200
        assert client.get(f"/api/v1/content/{draft.id}/render", headers=headers).status_code == 200

    def test_editor_can_read_draft(self, client):
        author = _make_user([UserRole.INSTRUCTOR])
        reviewer = _make_user([UserRole.REVIEWER])
        draft = _make_content(author.id)

        response = client.get(f"/api/v1/content/{draft.id}", headers=_auth_headers(reviewer))

        assert response.status_code == 200


@pytest.mark.integration
class TestAssessmentAttemptLimits:
    """Cover server-side attempt numbering and limits (#43)."""

    def test_single_attempt_assessment_rejects_second_submission(self, client, override_user):
        instructor = _make_user([UserRole.INSTRUCTOR])
        student = _make_user([UserRole.STUDENT])
        assessment = assessment_routes.assessment_service.create_assessment(
            title="One Shot", created_by=instructor.id
        )
        override_user(student)
        url = f"/api/v1/assessments/{assessment.id}/submissions"

        first = client.post(url)
        second = client.post(url, params={"attempt_number": 9})

        assert first.status_code == 200
        assert first.json()["attempt_number"] == 1
        assert second.status_code == 409

    def test_attempts_allowed_limits_submissions(self, client, override_user):
        student = _make_user([UserRole.STUDENT])
        assessment = assessment_routes.assessment_service.create_assessment(title="Two Shots")
        assessment.attempts_allowed = 2
        override_user(student)
        url = f"/api/v1/assessments/{assessment.id}/submissions"

        numbers = [client.post(url).json()["attempt_number"] for _ in range(2)]
        third = client.post(url)

        assert numbers == [1, 2]
        assert third.status_code == 409


@pytest.mark.integration
class TestCreateFieldsPersisted:
    """Cover create endpoints persisting supplied fields (#46)."""

    def test_content_parent_id_persists(self, client):
        instructor = _make_user([UserRole.INSTRUCTOR])
        headers = _auth_headers(instructor)
        parent = content_routes.content_service.create_content(
            title="Parent",
            content_type=ContentType.COURSE,
            format=ContentFormat.MARKDOWN,
            author_id=instructor.id,
        )

        response = client.post(
            "/api/v1/content/",
            headers=headers,
            json={
                "title": "Child",
                "content_type": "module",
                "format": "markdown",
                "parent_id": str(parent.id),
            },
        )

        assert response.status_code == 200
        children = client.get(f"/api/v1/content/{parent.id}/children", headers=headers).json()
        assert [child["id"] for child in children["children"]] == [response.json()["id"]]

    def test_assessment_instructions_and_creator_persist(self, client, override_user):
        instructor = _make_user([UserRole.INSTRUCTOR])
        override_user(instructor)

        response = client.post(
            "/api/v1/assessments/",
            json={"title": "Quiz", "instructions": "Answer all questions"},
        )

        assert response.status_code == 200
        assert response.json()["instructions"] == "Answer all questions"
        assessment = assessment_routes.assessment_service.get_assessment(
            UUID(response.json()["id"])
        )
        assert assessment is not None
        assert assessment.created_by == instructor.id

    def test_question_difficulty_and_explanation_persist(self, client, override_user):
        instructor = _make_user([UserRole.INSTRUCTOR])
        override_user(instructor)
        assessment = assessment_routes.assessment_service.create_assessment(title="Quiz")

        created = client.post(
            f"/api/v1/assessments/{assessment.id}/questions",
            json={
                "title": "Q1",
                "question_text": "1 + 1?",
                "question_type": "multiple_choice",
                "points": 1.0,
                "correct_answer": "2",
                "options": [{"id": "2", "text": "Two"}],
                "difficulty": "hard",
                "explanation": "Basic addition",
            },
        )

        assert created.status_code == 200
        assert created.json()["difficulty"] == "hard"
        assert created.json()["explanation"] == "Basic addition"

        listed = client.get(f"/api/v1/assessments/{assessment.id}/questions")
        assert listed.json()[0]["difficulty"] == "hard"
        assert listed.json()[0]["explanation"] == "Basic addition"
