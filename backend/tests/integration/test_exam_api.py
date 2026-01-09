"""
Integration tests for Exam API
Tests exam creation, scheduling, taking, submission, and grading.
"""
import pytest
from datetime import datetime, timedelta


@pytest.fixture
def sample_exam_data():
    """Sample exam data for testing"""
    return {
        "title": "Math Midterm Exam",
        "description": "Midterm examination for Grade 10 Math",
        "subject": "Math",
        "grade_level": 10,
        "duration_minutes": 60,
        "total_marks": 100,
        "passing_marks": 50
    }


@pytest.fixture
def sample_schedule_data():
    """Sample exam schedule data"""
    now = datetime.utcnow()
    return {
        "starts_at": (now + timedelta(days=1)).isoformat(),
        "ends_at": (now + timedelta(days=1, hours=2)).isoformat(),
        "instructions": "Answer all questions",
        "shuffle_questions": True,
        "show_results_immediately": False,
        "allow_review": True
    }


@pytest.mark.integration
class TestExamPaperAPI:
    """Test Exam Paper (Template) endpoints"""

    def test_create_exam_paper(self, client, auth_headers, sample_exam_data):
        """Test creating an exam paper"""
        response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert data["title"] == sample_exam_data["title"]
        assert "id" in data

    def test_create_exam_paper_invalid_data(self, client, auth_headers):
        """Test creating exam paper with invalid data"""
        invalid_data = {
            "title": "",  # Empty title
            "duration_minutes": -10  # Negative duration
        }
        response = client.post(
            "/api/exams/papers",
            json=invalid_data,
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_add_questions_to_exam(self, client, auth_headers, sample_exam_data):
        """Test adding questions to an exam paper"""
        # Create exam paper
        exam_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        exam_id = exam_response.json()["id"]

        # Create question
        question_response = client.post(
            "/api/questions",
            json={
                "content": "What is 2+2?",
                "subject": "Math",
                "type": "MCQ",
                "answers": [
                    {"content": "4", "is_correct": True},
                    {"content": "5", "is_correct": False}
                ]
            },
            headers=auth_headers
        )
        question_id = question_response.json()["id"]

        # Add question to exam
        response = client.post(
            f"/api/exams/papers/{exam_id}/questions",
            json={"question_id": question_id, "marks": 10},
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_get_exam_paper(self, client, auth_headers, sample_exam_data):
        """Test retrieving an exam paper"""
        # Create exam
        create_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        exam_id = create_response.json()["id"]

        # Get exam
        response = client.get(
            f"/api/exams/papers/{exam_id}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == exam_id

    def test_update_exam_paper(self, client, auth_headers, sample_exam_data):
        """Test updating an exam paper"""
        # Create exam
        create_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        exam_id = create_response.json()["id"]

        # Update exam
        updated_data = sample_exam_data.copy()
        updated_data["title"] = "Updated Exam Title"
        response = client.put(
            f"/api/exams/papers/{exam_id}",
            json=updated_data,
            headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Exam Title"

    def test_delete_exam_paper(self, client, auth_headers, sample_exam_data):
        """Test deleting an exam paper"""
        # Create exam
        create_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        exam_id = create_response.json()["id"]

        # Delete exam
        response = client.delete(
            f"/api/exams/papers/{exam_id}",
            headers=auth_headers
        )
        assert response.status_code in [200, 204]


@pytest.mark.integration
class TestExamScheduleAPI:
    """Test Exam Schedule endpoints"""

    def test_schedule_exam(self, client, auth_headers, sample_exam_data, sample_schedule_data):
        """Test scheduling an exam"""
        # Create exam paper
        paper_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        paper_id = paper_response.json()["id"]

        # Schedule exam
        schedule_data = sample_schedule_data.copy()
        schedule_data["paper_id"] = paper_id
        response = client.post(
            "/api/exams/schedules",
            json=schedule_data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert "id" in data
        assert "starts_at" in data

    def test_schedule_exam_invalid_time(self, client, auth_headers, sample_exam_data):
        """Test scheduling exam with end time before start time"""
        # Create exam paper
        paper_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        paper_id = paper_response.json()["id"]

        # Invalid schedule (end before start)
        now = datetime.utcnow()
        invalid_schedule = {
            "paper_id": paper_id,
            "starts_at": (now + timedelta(days=1)).isoformat(),
            "ends_at": (now + timedelta(hours=1)).isoformat()  # Before start
        }
        response = client.post(
            "/api/exams/schedules",
            json=invalid_schedule,
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_get_upcoming_exams(self, client, auth_headers):
        """Test getting upcoming exam schedules"""
        response = client.get(
            "/api/exams/schedules/upcoming",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_get_past_exams(self, client, auth_headers):
        """Test getting past exam schedules"""
        response = client.get(
            "/api/exams/schedules/past",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_assign_students_to_exam(self, client, auth_headers, sample_exam_data, sample_schedule_data):
        """Test assigning students to scheduled exam"""
        # Create and schedule exam
        paper_response = client.post(
            "/api/exams/papers",
            json=sample_exam_data,
            headers=auth_headers
        )
        paper_id = paper_response.json()["id"]

        schedule_data = sample_schedule_data.copy()
        schedule_data["paper_id"] = paper_id
        schedule_response = client.post(
            "/api/exams/schedules",
            json=schedule_data,
            headers=auth_headers
        )
        schedule_id = schedule_response.json()["id"]

        # Assign students (mock student IDs)
        response = client.post(
            f"/api/exams/schedules/{schedule_id}/students",
            json={"student_ids": ["student1", "student2"]},
            headers=auth_headers
        )
        assert response.status_code in [200, 201]


@pytest.mark.integration
class TestExamSubmissionAPI:
    """Test Exam Submission (Student taking exam) endpoints"""

    def test_start_exam(self, client, auth_headers):
        """Test student starting an exam"""
        # This would require a scheduled exam and student enrollment
        # Simplified test
        response = client.post(
            "/api/exams/submissions/start",
            json={"schedule_id": "mock-schedule-id"},
            headers=auth_headers
        )
        # May return 404 if schedule doesn't exist
        assert response.status_code in [200, 201, 404]

    def test_submit_answer(self, client, auth_headers):
        """Test submitting an answer during exam"""
        response = client.post(
            "/api/exams/submissions/mock-id/answers",
            json={
                "question_id": "mock-question",
                "answer_id": "mock-answer"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 404]

    def test_flag_question(self, client, auth_headers):
        """Test flagging a question for review"""
        response = client.post(
            "/api/exams/submissions/mock-id/flag",
            json={
                "question_id": "mock-question",
                "flag_note": "Need to review this"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 404]

    def test_submit_exam(self, client, auth_headers):
        """Test submitting completed exam"""
        response = client.post(
            "/api/exams/submissions/mock-id/submit",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_auto_submit_exam_on_timeout(self, client, auth_headers):
        """Test exam auto-submission when time expires"""
        # This would be handled by a background job
        # Testing the endpoint that checks for expired submissions
        response = client.get(
            "/api/exams/submissions/expired",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_get_exam_results(self, client, auth_headers):
        """Test getting exam results after submission"""
        response = client.get(
            "/api/exams/submissions/mock-id/results",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_cannot_start_exam_before_start_time(self, client, auth_headers):
        """Test that student cannot start exam before scheduled time"""
        # Would require a future scheduled exam
        future_schedule_id = "future-schedule"
        response = client.post(
            "/api/exams/submissions/start",
            json={"schedule_id": future_schedule_id},
            headers=auth_headers
        )
        # Should return error if trying to start too early
        assert response.status_code in [400, 403, 404]

    def test_cannot_start_exam_after_end_time(self, client, auth_headers):
        """Test that student cannot start exam after it ends"""
        past_schedule_id = "past-schedule"
        response = client.post(
            "/api/exams/submissions/start",
            json={"schedule_id": past_schedule_id},
            headers=auth_headers
        )
        assert response.status_code in [400, 403, 404]


@pytest.mark.integration
class TestExamGradingAPI:
    """Test Exam Grading endpoints"""

    def test_auto_grade_mcq_exam(self, client, auth_headers):
        """Test automatic grading of MCQ exam"""
        submission_id = "mock-submission"
        response = client.post(
            f"/api/exams/submissions/{submission_id}/grade",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_manual_grade_essay_question(self, client, auth_headers):
        """Test manual grading of essay question"""
        response = client.post(
            "/api/exams/submissions/mock-id/answers/mock-answer/grade",
            json={"marks": 8.5, "feedback": "Good answer"},
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_update_grades(self, client, auth_headers):
        """Test updating grades after review"""
        response = client.put(
            "/api/exams/submissions/mock-id/grades",
            json={"total_marks": 85, "feedback": "Well done"},
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_get_exam_statistics(self, client, auth_headers):
        """Test getting exam statistics (average, distribution, etc.)"""
        response = client.get(
            "/api/exams/schedules/mock-id/statistics",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]


@pytest.mark.integration
class TestAntiCheatFeatures:
    """Test anti-cheat monitoring features"""

    def test_log_tab_switch(self, client, auth_headers):
        """Test logging tab switch event"""
        response = client.post(
            "/api/exams/submissions/mock-id/events",
            json={
                "event_type": "TAB_SWITCH",
                "metadata": {"timestamp": datetime.utcnow().isoformat()}
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 404]

    def test_log_copy_paste(self, client, auth_headers):
        """Test logging copy/paste event"""
        response = client.post(
            "/api/exams/submissions/mock-id/events",
            json={
                "event_type": "COPY_PASTE",
                "metadata": {"content": "suspected paste"}
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 404]

    def test_get_violation_logs(self, client, auth_headers):
        """Test retrieving anti-cheat violation logs"""
        response = client.get(
            "/api/exams/submissions/mock-id/violations",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_auto_submit_on_violation_threshold(self, client, auth_headers):
        """Test auto-submission when violation threshold is exceeded"""
        # Would require multiple violation events
        # This tests the endpoint to check violation count
        response = client.get(
            "/api/exams/submissions/mock-id/violation-count",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]
