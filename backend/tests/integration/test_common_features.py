"""
Integration tests for common user features:
- Register
- Login
- Forgot/reset password
- Profile management (update, change password, avatar)
"""
from __future__ import annotations

from base64 import b64decode
from io import BytesIO
import os

import pytest


pytestmark = pytest.mark.integration


def register_user(client, email: str, password: str, name: str, role: str = "TEACHER"):
    return client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
            "name": name,
            "role": role,
        },
    )


def login_user(client, email: str, password: str):
    return client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class TestCommonAuth:
    def test_register_and_login_success(self, client):
        register_resp = register_user(client, "user1@example.com", "Test123!@#", "User One")
        assert register_resp.status_code in (200, 201)
        register_data = register_resp.json()
        assert "access_token" in register_data
        assert register_data.get("user", {}).get("email") == "user1@example.com"

        login_resp = login_user(client, "user1@example.com", "Test123!@#")
        assert login_resp.status_code == 200
        login_data = login_resp.json()
        assert "access_token" in login_data
        assert login_data.get("user", {}).get("email") == "user1@example.com"

    def test_register_duplicate_email(self, client):
        register_resp = register_user(client, "dupe@example.com", "Test123!@#", "User Dupe")
        assert register_resp.status_code in (200, 201)

        second_resp = register_user(client, "dupe@example.com", "Test123!@#", "User Dupe 2")
        assert second_resp.status_code == 400

    def test_login_invalid_password(self, client):
        register_resp = register_user(client, "badpass@example.com", "Test123!@#", "User Bad")
        assert register_resp.status_code in (200, 201)

        login_resp = login_user(client, "badpass@example.com", "WrongPass123")
        assert login_resp.status_code == 401

    def test_forgot_and_reset_password_flow(self, client):
        register_resp = register_user(client, "reset@example.com", "OldPass123", "Reset User")
        assert register_resp.status_code in (200, 201)

        forgot_resp = client.post("/auth/forgot-password", json={"email": "reset@example.com"})
        assert forgot_resp.status_code == 200
        forgot_data = forgot_resp.json()
        token = forgot_data.get("reset_token")
        if not token:
            pytest.skip("reset_token không được trả về (APP_ENV=production)")

        reset_resp = client.post(
            "/auth/reset-password",
            json={"token": token, "new_password": "NewPass123"},
        )
        assert reset_resp.status_code == 200
        assert reset_resp.json().get("status") == "password_reset"

        old_login = login_user(client, "reset@example.com", "OldPass123")
        assert old_login.status_code == 401

        new_login = login_user(client, "reset@example.com", "NewPass123")
        assert new_login.status_code == 200

    def test_forgot_password_unknown_email(self, client):
        resp = client.post("/auth/forgot-password", json={"email": "unknown@example.com"})
        assert resp.status_code == 404


class TestCommonProfile:
    def test_profile_update_change_password_and_avatar(self, client):
        register_resp = register_user(client, "profile@example.com", "Test123!@#", "Profile User")
        assert register_resp.status_code in (200, 201)

        login_resp = login_user(client, "profile@example.com", "Test123!@#")
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]
        headers = auth_header(token)

        profile_resp = client.get("/api/profile", headers=headers)
        assert profile_resp.status_code == 200
        assert profile_resp.json().get("email") == "profile@example.com"

        update_resp = client.put(
            "/api/profile",
            headers=headers,
            json={"name": "Updated User", "school": "Test School", "department": "Test Dept"},
        )
        assert update_resp.status_code == 200
        updated = update_resp.json()
        assert updated.get("name") == "Updated User"
        assert updated.get("school") == "Test School"
        assert updated.get("department") == "Test Dept"

        change_resp = client.post(
            "/api/profile/change-password",
            headers=headers,
            json={"old_password": "Test123!@#", "new_password": "NewPass123"},
        )
        assert change_resp.status_code == 200
        assert change_resp.json().get("status") == "password_changed"

        relogin = login_user(client, "profile@example.com", "NewPass123")
        assert relogin.status_code == 200

        if os.environ.get("RUN_MINIO_TESTS") != "1":
            pytest.skip("MinIO not configured for avatar upload test")

        # Upload avatar (1x1 PNG)
        png_bytes = b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
        )
        files = {"file": ("avatar.png", BytesIO(png_bytes), "image/png")}
        avatar_resp = client.post("/api/profile/avatar", headers=headers, files=files)
        assert avatar_resp.status_code == 200
        avatar_data = avatar_resp.json()
        avatar_path = avatar_data.get("avatar")
        assert avatar_path
