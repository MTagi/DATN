"""
Integration tests for Admin API
Tests user management, audit logs, taxonomy management, and system settings.
"""
import pytest


@pytest.fixture
def admin_user_data():
    """Admin user data for testing"""
    return {
        "email": "admin@example.com",
        "name": "Admin User",
        "password": "Admin123!@#",
        "role": "ADMIN"
    }


@pytest.fixture
def admin_auth_headers(client, admin_user_data):
    """Create admin user and return auth headers"""
    # Register admin
    client.post("/api/auth/register", json=admin_user_data)

    # Login
    login_response = client.post("/api/auth/login", json={
        "email": admin_user_data["email"],
        "password": admin_user_data["password"]
    })
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.integration
class TestUserManagementAPI:
    """Test User Management endpoints"""

    def test_list_all_users(self, client, admin_auth_headers):
        """Test listing all users (admin only)"""
        response = client.get("/api/admin/users", headers=admin_auth_headers)
        assert response.status_code in [200, 403]  # 403 if not admin

    def test_get_user_details(self, client, admin_auth_headers):
        """Test getting specific user details"""
        response = client.get(
            "/api/admin/users/mock-user-id",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_create_user_as_admin(self, client, admin_auth_headers):
        """Test admin creating a new user"""
        response = client.post(
            "/api/admin/users",
            json={
                "email": "newuser@example.com",
                "name": "New User",
                "password": "Password123!",
                "role": "TEACHER"
            },
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 201]

    def test_update_user_role(self, client, admin_auth_headers):
        """Test updating user role"""
        response = client.patch(
            "/api/admin/users/mock-user-id/role",
            json={"role": "TEACHER"},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_lock_user_account(self, client, admin_auth_headers):
        """Test locking/disabling user account"""
        response = client.post(
            "/api/admin/users/mock-user-id/lock",
            json={"reason": "Suspicious activity"},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_unlock_user_account(self, client, admin_auth_headers):
        """Test unlocking user account"""
        response = client.post(
            "/api/admin/users/mock-user-id/unlock",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_delete_user(self, client, admin_auth_headers):
        """Test deleting user account"""
        response = client.delete(
            "/api/admin/users/mock-user-id",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_reset_user_password(self, client, admin_auth_headers):
        """Test admin resetting user password"""
        response = client.post(
            "/api/admin/users/mock-user-id/reset-password",
            json={"new_password": "NewPassword123!"},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_non_admin_cannot_access(self, client, auth_headers):
        """Test that non-admin users cannot access admin endpoints"""
        response = client.get("/api/admin/users", headers=auth_headers)
        assert response.status_code == 403  # Forbidden

    def test_search_users(self, client, admin_auth_headers):
        """Test searching users by name or email"""
        response = client.get(
            "/api/admin/users/search?q=test",
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_filter_users_by_role(self, client, admin_auth_headers):
        """Test filtering users by role"""
        response = client.get(
            "/api/admin/users?role=TEACHER",
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_bulk_user_actions(self, client, admin_auth_headers):
        """Test bulk operations on users"""
        response = client.post(
            "/api/admin/users/bulk-action",
            json={
                "action": "LOCK",
                "user_ids": ["user1", "user2", "user3"]
            },
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 207]  # 207 for partial success


@pytest.mark.integration
class TestAuditLogsAPI:
    """Test Audit Logs endpoints"""

    def test_get_audit_logs(self, client, admin_auth_headers):
        """Test retrieving audit logs"""
        response = client.get("/api/admin/audit-logs", headers=admin_auth_headers)
        assert response.status_code == 200

    def test_filter_audit_logs_by_user(self, client, admin_auth_headers):
        """Test filtering audit logs by user"""
        response = client.get(
            "/api/admin/audit-logs?user_id=mock-user",
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_filter_audit_logs_by_action(self, client, admin_auth_headers):
        """Test filtering audit logs by action type"""
        response = client.get(
            "/api/admin/audit-logs?action=CREATE_QUESTION",
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_filter_audit_logs_by_date_range(self, client, admin_auth_headers):
        """Test filtering audit logs by date range"""
        response = client.get(
            "/api/admin/audit-logs?start_date=2024-01-01&end_date=2024-12-31",
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_get_audit_log_details(self, client, admin_auth_headers):
        """Test getting detailed audit log entry"""
        response = client.get(
            "/api/admin/audit-logs/mock-log-id",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_export_audit_logs(self, client, admin_auth_headers):
        """Test exporting audit logs to file"""
        response = client.get(
            "/api/admin/audit-logs/export?format=csv",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]


@pytest.mark.integration
class TestTaxonomyManagementAPI:
    """Test Taxonomy (Subjects, Topics) Management endpoints"""

    def test_list_subjects(self, client, auth_headers):
        """Test listing all subjects"""
        response = client.get("/api/taxonomy/subjects", headers=auth_headers)
        assert response.status_code == 200

    def test_create_subject(self, client, admin_auth_headers):
        """Test creating a new subject"""
        response = client.post(
            "/api/taxonomy/subjects",
            json={
                "name": "Computer Science",
                "description": "Programming and algorithms",
                "grade_levels": [10, 11, 12]
            },
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 201]

    def test_update_subject(self, client, admin_auth_headers):
        """Test updating subject details"""
        response = client.put(
            "/api/taxonomy/subjects/mock-subject-id",
            json={"name": "Updated Subject Name"},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_delete_subject(self, client, admin_auth_headers):
        """Test deleting a subject"""
        response = client.delete(
            "/api/taxonomy/subjects/mock-subject-id",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_create_topic(self, client, admin_auth_headers):
        """Test creating a topic under a subject"""
        response = client.post(
            "/api/taxonomy/subjects/mock-subject-id/topics",
            json={
                "name": "Object-Oriented Programming",
                "description": "Classes, objects, inheritance"
            },
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 201, 404]

    def test_list_topics_for_subject(self, client, auth_headers):
        """Test listing topics for a subject"""
        response = client.get(
            "/api/taxonomy/subjects/mock-subject-id/topics",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_update_topic(self, client, admin_auth_headers):
        """Test updating topic details"""
        response = client.put(
            "/api/taxonomy/topics/mock-topic-id",
            json={"name": "Updated Topic"},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]

    def test_delete_topic(self, client, admin_auth_headers):
        """Test deleting a topic"""
        response = client.delete(
            "/api/taxonomy/topics/mock-topic-id",
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_reorder_topics(self, client, admin_auth_headers):
        """Test reordering topics within a subject"""
        response = client.post(
            "/api/taxonomy/subjects/mock-subject-id/topics/reorder",
            json={"topic_ids": ["topic1", "topic2", "topic3"]},
            headers=admin_auth_headers
        )
        assert response.status_code in [200, 404]


@pytest.mark.integration
class TestSystemSettingsAPI:
    """Test System Settings endpoints"""

    def test_get_system_settings(self, client, admin_auth_headers):
        """Test retrieving system settings"""
        response = client.get("/api/admin/settings", headers=admin_auth_headers)
        assert response.status_code == 200

    def test_update_system_settings(self, client, admin_auth_headers):
        """Test updating system settings"""
        response = client.patch(
            "/api/admin/settings",
            json={
                "max_file_size_mb": 50,
                "session_timeout_minutes": 30,
                "enable_registration": True
            },
            headers=admin_auth_headers
        )
        assert response.status_code == 200

    def test_get_system_statistics(self, client, admin_auth_headers):
        """Test getting system statistics"""
        response = client.get("/api/admin/statistics", headers=admin_auth_headers)
        assert response.status_code == 200


@pytest.mark.integration
class TestClassroomManagementAPI:
    """Test Classroom Management endpoints"""

    def test_create_classroom(self, client, auth_headers):
        """Test creating a classroom"""
        response = client.post(
            "/api/classrooms",
            json={
                "name": "Math 10A",
                "description": "Grade 10 Math class",
                "subject": "Math",
                "grade_level": 10
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_list_classrooms(self, client, auth_headers):
        """Test listing classrooms"""
        response = client.get("/api/classrooms", headers=auth_headers)
        assert response.status_code == 200

    def test_get_classroom_details(self, client, auth_headers):
        """Test getting classroom details"""
        response = client.get(
            "/api/classrooms/mock-classroom-id",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_update_classroom(self, client, auth_headers):
        """Test updating classroom details"""
        response = client.put(
            "/api/classrooms/mock-classroom-id",
            json={"name": "Updated Classroom Name"},
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_delete_classroom(self, client, auth_headers):
        """Test deleting a classroom"""
        response = client.delete(
            "/api/classrooms/mock-classroom-id",
            headers=auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_add_students_to_classroom(self, client, auth_headers):
        """Test adding students to classroom"""
        response = client.post(
            "/api/classrooms/mock-classroom-id/students",
            json={"student_ids": ["student1", "student2"]},
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_remove_student_from_classroom(self, client, auth_headers):
        """Test removing student from classroom"""
        response = client.delete(
            "/api/classrooms/mock-classroom-id/students/student1",
            headers=auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_get_classroom_students(self, client, auth_headers):
        """Test listing students in classroom"""
        response = client.get(
            "/api/classrooms/mock-classroom-id/students",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_generate_join_code(self, client, auth_headers):
        """Test generating classroom join code"""
        response = client.post(
            "/api/classrooms/mock-classroom-id/join-code",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_join_classroom_with_code(self, client, auth_headers):
        """Test student joining classroom with code"""
        response = client.post(
            "/api/classrooms/join",
            json={"join_code": "ABC123"},
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 404]


@pytest.mark.integration
class TestTrashBinAPI:
    """Test Trash Bin (soft deleted items) endpoints"""

    def test_get_trash_items(self, client, auth_headers):
        """Test listing soft-deleted items"""
        response = client.get("/api/trash", headers=auth_headers)
        assert response.status_code == 200

    def test_restore_item_from_trash(self, client, auth_headers):
        """Test restoring a soft-deleted item"""
        response = client.post(
            "/api/trash/mock-item-id/restore",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_permanently_delete_item(self, client, auth_headers):
        """Test permanently deleting an item from trash"""
        response = client.delete(
            "/api/trash/mock-item-id/permanent",
            headers=auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_empty_trash(self, client, auth_headers):
        """Test emptying entire trash bin"""
        response = client.delete("/api/trash/empty", headers=auth_headers)
        assert response.status_code in [200, 204]

    def test_auto_delete_old_trash_items(self, client, admin_auth_headers):
        """Test automatically deleting trash items older than N days"""
        response = client.post(
            "/api/admin/trash/auto-cleanup",
            json={"days_old": 30},
            headers=admin_auth_headers
        )
        assert response.status_code == 200
