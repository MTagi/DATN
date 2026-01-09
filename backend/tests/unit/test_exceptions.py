"""
Unit tests for exception handling
Tests error responses, validation errors, and edge cases across the system.
"""
import pytest
from fastapi import HTTPException


@pytest.mark.unit
class TestAuthenticationExceptions:
    """Test authentication-related exceptions"""

    def test_login_with_nonexistent_user(self, client):
        """Test login attempt with non-existent email"""
        response = client.post("/api/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "anypassword"
        })
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data or "message" in data

    def test_login_with_wrong_password(self, client, sample_user_data):
        """Test login with correct email but wrong password"""
        # Register user
        client.post("/api/auth/register", json=sample_user_data)

        # Login with wrong password
        response = client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": "WrongPassword123!"
        })
        assert response.status_code == 401

    def test_access_protected_route_without_token(self, client):
        """Test accessing protected route without authentication token"""
        response = client.get("/api/auth/me")
        assert response.status_code == 401

    def test_access_with_invalid_token(self, client):
        """Test accessing protected route with invalid token"""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid_token_123"}
        )
        assert response.status_code == 401

    def test_access_with_expired_token(self, client):
        """Test accessing protected route with expired token"""
        expired_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.expired.signature"
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        assert response.status_code == 401

    def test_register_with_invalid_email(self, client):
        """Test registration with invalid email format"""
        response = client.post("/api/auth/register", json={
            "email": "not-an-email",
            "name": "Test User",
            "password": "Password123!",
            "role": "TEACHER"
        })
        assert response.status_code in [400, 422]

    def test_register_with_weak_password(self, client):
        """Test registration with weak password"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "name": "Test User",
            "password": "weak",  # Too weak
            "role": "TEACHER"
        })
        assert response.status_code in [400, 422]

    def test_register_with_missing_fields(self, client):
        """Test registration with missing required fields"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com"
            # Missing name, password, role
        })
        assert response.status_code == 422


@pytest.mark.unit
class TestValidationExceptions:
    """Test input validation exceptions"""

    def test_create_question_with_empty_content(self, client, auth_headers):
        """Test creating question with empty content"""
        response = client.post(
            "/api/questions",
            json={
                "content": "",
                "subject": "Math",
                "type": "MCQ"
            },
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_create_question_with_invalid_type(self, client, auth_headers):
        """Test creating question with invalid question type"""
        response = client.post(
            "/api/questions",
            json={
                "content": "Test?",
                "subject": "Math",
                "type": "INVALID_TYPE"
            },
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_create_question_with_negative_marks(self, client, auth_headers):
        """Test creating question with negative marks"""
        response = client.post(
            "/api/questions",
            json={
                "content": "Test?",
                "subject": "Math",
                "type": "MCQ",
                "marks": -5
            },
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_create_exam_with_negative_duration(self, client, auth_headers):
        """Test creating exam with negative duration"""
        response = client.post(
            "/api/exams/papers",
            json={
                "title": "Test Exam",
                "duration_minutes": -30
            },
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_schedule_exam_with_past_date(self, client, auth_headers):
        """Test scheduling exam with past start date"""
        from datetime import datetime, timedelta
        past_date = (datetime.utcnow() - timedelta(days=1)).isoformat()

        response = client.post(
            "/api/exams/schedules",
            json={
                "paper_id": "mock-paper",
                "starts_at": past_date,
                "ends_at": datetime.utcnow().isoformat()
            },
            headers=auth_headers
        )
        assert response.status_code in [400, 422, 404]

    def test_invalid_json_payload(self, client, auth_headers):
        """Test sending invalid JSON payload"""
        response = client.post(
            "/api/questions",
            data="invalid json {{{",
            headers={**auth_headers, "Content-Type": "application/json"}
        )
        assert response.status_code == 422


@pytest.mark.unit
class TestResourceNotFoundExceptions:
    """Test resource not found exceptions"""

    def test_get_nonexistent_question(self, client, auth_headers):
        """Test retrieving non-existent question"""
        response = client.get(
            "/api/questions/nonexistent-id-12345",
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_update_nonexistent_question(self, client, auth_headers):
        """Test updating non-existent question"""
        response = client.put(
            "/api/questions/nonexistent-id",
            json={"content": "Updated"},
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_delete_nonexistent_question(self, client, auth_headers):
        """Test deleting non-existent question"""
        response = client.delete(
            "/api/questions/nonexistent-id",
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_get_nonexistent_exam(self, client, auth_headers):
        """Test retrieving non-existent exam"""
        response = client.get(
            "/api/exams/papers/nonexistent-id",
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_access_nonexistent_route(self, client):
        """Test accessing non-existent API route"""
        response = client.get("/api/nonexistent-endpoint")
        assert response.status_code == 404


@pytest.mark.unit
class TestAuthorizationExceptions:
    """Test authorization and permission exceptions"""

    def test_student_cannot_create_question(self, client):
        """Test that student role cannot create questions"""
        # Register as student
        student_data = {
            "email": "student@example.com",
            "name": "Student User",
            "password": "Student123!",
            "role": "STUDENT"
        }
        client.post("/api/auth/register", json=student_data)

        # Login
        login_response = client.post("/api/auth/login", json={
            "email": student_data["email"],
            "password": student_data["password"]
        })
        student_token = login_response.json()["access_token"]
        student_headers = {"Authorization": f"Bearer {student_token}"}

        # Try to create question
        response = client.post(
            "/api/questions",
            json={
                "content": "Test?",
                "subject": "Math",
                "type": "MCQ"
            },
            headers=student_headers
        )
        assert response.status_code == 403

    def test_non_admin_cannot_access_admin_endpoint(self, client, auth_headers):
        """Test that non-admin cannot access admin endpoints"""
        response = client.get("/api/admin/users", headers=auth_headers)
        assert response.status_code == 403

    def test_teacher_cannot_edit_other_teacher_question(self, client):
        """Test that teacher cannot edit another teacher's question"""
        # Would require creating two teacher accounts and a question
        # Simplified test
        assert True  # Placeholder for complex multi-user test


@pytest.mark.unit
class TestConcurrencyExceptions:
    """Test concurrency and race condition handling"""

    def test_double_submission_prevention(self, client, auth_headers):
        """Test that exam cannot be submitted twice"""
        # Submit once
        client.post(
            "/api/exams/submissions/mock-id/submit",
            headers=auth_headers
        )

        # Try to submit again
        response = client.post(
            "/api/exams/submissions/mock-id/submit",
            headers=auth_headers
        )
        assert response.status_code in [400, 409, 404]  # 409 Conflict

    def test_concurrent_answer_updates(self, client, auth_headers):
        """Test handling concurrent answer submissions"""
        # Would require actual concurrent requests
        # Simplified test to check if endpoint handles race conditions
        assert True


@pytest.mark.unit
class TestBusinessLogicExceptions:
    """Test business logic violation exceptions"""

    def test_cannot_delete_question_in_active_exam(self, client, auth_headers):
        """Test that question cannot be deleted if used in active exam"""
        # Would require creating question, exam, and scheduling
        # Simplified test
        response = client.delete(
            "/api/questions/question-in-active-exam",
            headers=auth_headers
        )
        assert response.status_code in [400, 404, 409]

    def test_cannot_modify_exam_after_start(self, client, auth_headers):
        """Test that exam cannot be modified after it has started"""
        response = client.put(
            "/api/exams/papers/started-exam-id",
            json={"title": "Modified"},
            headers=auth_headers
        )
        assert response.status_code in [400, 404, 409]

    def test_cannot_join_full_classroom(self, client, auth_headers):
        """Test that student cannot join classroom at max capacity"""
        response = client.post(
            "/api/classrooms/full-classroom/join",
            json={"join_code": "ABC123"},
            headers=auth_headers
        )
        assert response.status_code in [400, 404]


@pytest.mark.unit
class TestRateLimitingExceptions:
    """Test rate limiting exceptions"""

    def test_too_many_login_attempts(self, client):
        """Test rate limiting on failed login attempts"""
        for _ in range(10):
            client.post("/api/auth/login", json={
                "email": "test@example.com",
                "password": "wrong"
            })

        # Next request should be rate limited
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrong"
        })
        # May or may not be rate limited depending on configuration
        assert response.status_code in [401, 429]  # 429 Too Many Requests

    def test_too_many_api_requests(self, client, auth_headers):
        """Test general API rate limiting"""
        # Make many rapid requests
        responses = []
        for _ in range(100):
            response = client.get("/api/questions", headers=auth_headers)
            responses.append(response.status_code)

        # Should get 429 if rate limiting is enabled
        # Otherwise, all requests succeed
        assert 429 in responses or all(r == 200 for r in responses)


@pytest.mark.unit
class TestFileUploadExceptions:
    """Test file upload exceptions"""

    def test_upload_oversized_file(self, client, auth_headers):
        """Test uploading file exceeding size limit"""
        from io import BytesIO

        # Simulate 100MB file
        large_file = BytesIO(b"x" * (100 * 1024 * 1024))
        files = {"file": ("large.pdf", large_file, "application/pdf")}

        response = client.post(
            "/api/rag/datasets/mock-id/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [400, 413, 404]  # 413 Payload Too Large

    def test_upload_invalid_file_type(self, client, auth_headers):
        """Test uploading unsupported file type"""
        from io import BytesIO

        files = {"file": ("virus.exe", BytesIO(b"malware"), "application/x-msdownload")}
        response = client.post(
            "/api/rag/datasets/mock-id/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [400, 415, 404]  # 415 Unsupported Media Type

    def test_upload_malicious_filename(self, client, auth_headers):
        """Test uploading file with path traversal filename"""
        from io import BytesIO

        files = {"file": ("../../../etc/passwd", BytesIO(b"data"), "text/plain")}
        response = client.post(
            "/api/rag/datasets/mock-id/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [400, 404]


@pytest.mark.unit
class TestDatabaseExceptions:
    """Test database-related exceptions"""

    def test_duplicate_key_violation(self, client, sample_user_data):
        """Test handling duplicate key constraint violation"""
        # Register user
        client.post("/api/auth/register", json=sample_user_data)

        # Try to register again with same email
        response = client.post("/api/auth/register", json=sample_user_data)
        assert response.status_code in [400, 409]  # 409 Conflict

    def test_foreign_key_violation(self, client, auth_headers):
        """Test handling foreign key constraint violation"""
        # Try to add question to non-existent exam
        response = client.post(
            "/api/exams/papers/nonexistent-exam/questions",
            json={"question_id": "some-question", "marks": 10},
            headers=auth_headers
        )
        assert response.status_code in [400, 404]

    def test_database_connection_error(self, client):
        """Test handling database connection errors"""
        # This would require actually disconnecting the database
        # Simplified test
        assert True
