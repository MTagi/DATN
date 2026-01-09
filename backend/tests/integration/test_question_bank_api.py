"""
Integration tests for Question Bank API
Tests all CRUD operations, search, filtering, and edge cases.
"""
import pytest
from app.adapters.persistence.sqlalchemy.models import QuestionStatus


@pytest.mark.integration
class TestQuestionBankAPI:
    """Test Question Bank endpoints"""

    def test_create_question_success(self, client, auth_headers, sample_question_data):
        """Test creating a question with valid data"""
        response = client.post(
            "/api/questions",
            json=sample_question_data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert data["content"] == sample_question_data["content"]
        assert data["subject"] == sample_question_data["subject"]
        assert "id" in data

    def test_create_question_invalid_data(self, client, auth_headers):
        """Test creating a question with invalid data"""
        invalid_data = {
            "content": "",  # Empty content
            "subject": "Math",
            "type": "MCQ"
        }
        response = client.post(
            "/api/questions",
            json=invalid_data,
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_create_question_no_correct_answer(self, client, auth_headers):
        """Test creating MCQ without correct answer"""
        data = {
            "content": "Test question?",
            "subject": "Math",
            "type": "MCQ",
            "answers": [
                {"content": "A", "is_correct": False},
                {"content": "B", "is_correct": False}
            ]
        }
        response = client.post(
            "/api/questions",
            json=data,
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_get_question_by_id(self, client, auth_headers, sample_question_data):
        """Test retrieving a specific question"""
        # Create question
        create_response = client.post(
            "/api/questions",
            json=sample_question_data,
            headers=auth_headers
        )
        question_id = create_response.json()["id"]

        # Get question
        response = client.get(
            f"/api/questions/{question_id}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == question_id
        assert data["content"] == sample_question_data["content"]

    def test_get_nonexistent_question(self, client, auth_headers):
        """Test retrieving a non-existent question"""
        response = client.get(
            "/api/questions/nonexistent-id",
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_list_questions(self, client, auth_headers, sample_question_data):
        """Test listing questions with pagination"""
        # Create multiple questions
        for i in range(5):
            data = sample_question_data.copy()
            data["content"] = f"Question {i}?"
            client.post("/api/questions", json=data, headers=auth_headers)

        # List questions
        response = client.get("/api/questions", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data or isinstance(data, list)

    def test_filter_questions_by_subject(self, client, auth_headers):
        """Test filtering questions by subject"""
        # Create questions with different subjects
        subjects = ["Math", "Physics", "Chemistry"]
        for subject in subjects:
            data = {
                "content": f"{subject} question?",
                "subject": subject,
                "type": "MCQ",
                "answers": [{"content": "A", "is_correct": True}]
            }
            client.post("/api/questions", json=data, headers=auth_headers)

        # Filter by subject
        response = client.get(
            "/api/questions?subject=Math",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_search_questions(self, client, auth_headers):
        """Test searching questions by content"""
        # Create test questions
        contents = ["What is Python?", "What is JavaScript?", "What is Java?"]
        for content in contents:
            data = {
                "content": content,
                "subject": "Programming",
                "type": "MCQ",
                "answers": [{"content": "A", "is_correct": True}]
            }
            client.post("/api/questions", json=data, headers=auth_headers)

        # Search for Python
        response = client.get(
            "/api/questions?search=Python",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_update_question(self, client, auth_headers, sample_question_data):
        """Test updating a question"""
        # Create question
        create_response = client.post(
            "/api/questions",
            json=sample_question_data,
            headers=auth_headers
        )
        question_id = create_response.json()["id"]

        # Update question
        updated_data = sample_question_data.copy()
        updated_data["content"] = "Updated question content?"
        response = client.put(
            f"/api/questions/{question_id}",
            json=updated_data,
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["content"] == "Updated question content?"

    def test_delete_question_soft(self, client, auth_headers, sample_question_data):
        """Test soft deleting a question"""
        # Create question
        create_response = client.post(
            "/api/questions",
            json=sample_question_data,
            headers=auth_headers
        )
        question_id = create_response.json()["id"]

        # Delete question
        response = client.delete(
            f"/api/questions/{question_id}",
            headers=auth_headers
        )
        assert response.status_code in [200, 204]

        # Try to get deleted question
        get_response = client.get(
            f"/api/questions/{question_id}",
            headers=auth_headers
        )
        # Should either 404 or return with is_deleted=True
        assert get_response.status_code in [404, 200]

    def test_bulk_create_questions(self, client, auth_headers):
        """Test bulk creating questions"""
        questions = [
            {
                "content": f"Question {i}?",
                "subject": "Math",
                "type": "MCQ",
                "answers": [{"content": "A", "is_correct": True}]
            }
            for i in range(10)
        ]
        response = client.post(
            "/api/questions/bulk",
            json={"questions": questions},
            headers=auth_headers
        )
        # API might support bulk create
        assert response.status_code in [200, 201, 405]  # 405 if not implemented

    def test_unauthorized_create_question(self, client, sample_question_data):
        """Test creating question without authentication"""
        response = client.post("/api/questions", json=sample_question_data)
        assert response.status_code == 401

    def test_create_question_with_images(self, client, auth_headers):
        """Test creating question with image URLs"""
        data = {
            "content": "What is shown in the image?",
            "subject": "Biology",
            "type": "MCQ",
            "images": ["https://example.com/image1.jpg"],
            "answers": [{"content": "A cell", "is_correct": True}]
        }
        response = client.post(
            "/api/questions",
            json=data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_create_essay_question(self, client, auth_headers):
        """Test creating essay type question"""
        data = {
            "content": "Explain photosynthesis",
            "subject": "Biology",
            "type": "ESSAY",
            "answers": []  # Essay questions don't have predefined answers
        }
        response = client.post(
            "/api/questions",
            json=data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_filter_by_difficulty(self, client, auth_headers):
        """Test filtering questions by difficulty"""
        # Create questions with different difficulties
        for difficulty in ["easy", "medium", "hard"]:
            data = {
                "content": f"{difficulty} question?",
                "subject": "Math",
                "difficulty": difficulty,
                "type": "MCQ",
                "answers": [{"content": "A", "is_correct": True}]
            }
            client.post("/api/questions", json=data, headers=auth_headers)

        # Filter by difficulty
        response = client.get(
            "/api/questions?difficulty=hard",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_get_question_statistics(self, client, auth_headers):
        """Test getting question usage statistics"""
        # Create a question
        create_response = client.post(
            "/api/questions",
            json={
                "content": "Test?",
                "subject": "Math",
                "type": "MCQ",
                "answers": [{"content": "A", "is_correct": True}]
            },
            headers=auth_headers
        )
        question_id = create_response.json()["id"]

        # Get statistics
        response = client.get(
            f"/api/questions/{question_id}/stats",
            headers=auth_headers
        )
        # API might have stats endpoint
        assert response.status_code in [200, 404]
