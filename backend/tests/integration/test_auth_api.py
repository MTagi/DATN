"""
Integration tests for authentication API
"""
import pytest


@pytest.mark.integration
class TestAuthAPI:
    """Test authentication endpoints"""

    def test_register_user(self, client):
        """Test user registration"""
        response = client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "name": "New User",
            "password": "Password123!",
            "role": "TEACHER"
        })
        assert response.status_code in [200, 201]
        data = response.json()
        assert "id" in data
        assert data["email"] == "newuser@example.com"

    def test_register_duplicate_email(self, client, sample_user_data):
        """Test registration with duplicate email"""
        # First registration
        client.post("/api/auth/register", json=sample_user_data)

        # Duplicate registration
        response = client.post("/api/auth/register", json=sample_user_data)
        assert response.status_code in [400, 409]

    def test_login_valid_credentials(self, client, sample_user_data):
        """Test login with valid credentials"""
        # Register user
        client.post("/api/auth/register", json=sample_user_data)

        # Login
        response = client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": sample_user_data["password"]
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_invalid_credentials(self, client, sample_user_data):
        """Test login with invalid credentials"""
        # Register user
        client.post("/api/auth/register", json=sample_user_data)

        # Login with wrong password
        response = client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": "WrongPassword"
        })
        assert response.status_code == 401

    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data

    def test_unauthorized_access(self, client):
        """Test accessing protected route without auth"""
        response = client.get("/api/auth/me")
        assert response.status_code == 401
