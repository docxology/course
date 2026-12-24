"""Regression tests for security and contract audit findings."""

from uuid import uuid4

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
