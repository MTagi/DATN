"""
Unit tests for validation utilities
"""
import pytest
from app.infrastructure.security.validation import (
    sanitize_html,
    sanitize_text,
    validate_email,
    validate_filename,
    validate_file_size,
)


class TestSanitization:
    """Test HTML and text sanitization"""

    def test_sanitize_html_removes_script_tags(self):
        """Test that script tags are removed"""
        dirty = '<p>Hello</p><script>alert("xss")</script>'
        clean = sanitize_html(dirty)
        assert '<script>' not in clean
        assert 'alert' not in clean
        assert '<p>Hello</p>' in clean

    def test_sanitize_html_allows_safe_tags(self):
        """Test that safe HTML tags are allowed"""
        content = '<p>Hello <strong>world</strong></p>'
        clean = sanitize_html(content)
        assert clean == content

    def test_sanitize_text_removes_all_html(self):
        """Test that all HTML is removed from text"""
        dirty = '<p>Hello <strong>world</strong></p>'
        clean = sanitize_text(dirty)
        assert '<' not in clean
        assert '>' not in clean
        assert clean == 'Hello world'

    def test_sanitize_html_removes_dangerous_attributes(self):
        """Test that dangerous attributes are removed"""
        dirty = '<a href="javascript:alert(1)" onclick="alert(1)">Click</a>'
        clean = sanitize_html(dirty)
        assert 'javascript:' not in clean
        assert 'onclick' not in clean


class TestValidation:
    """Test validation functions"""

    def test_validate_email_valid(self):
        """Test valid email validation"""
        assert validate_email("test@example.com") is True
        assert validate_email("user.name+tag@example.co.uk") is True

    def test_validate_email_invalid(self):
        """Test invalid email validation"""
        assert validate_email("not-an-email") is False
        assert validate_email("@example.com") is False
        assert validate_email("user@") is False

    def test_validate_filename_safe(self):
        """Test safe filename validation"""
        assert validate_filename("document.pdf") is True
        assert validate_filename("my_file_123.txt") is True

    def test_validate_filename_dangerous(self):
        """Test dangerous filename validation"""
        assert validate_filename("../../../etc/passwd") is False
        assert validate_filename("file<script>.txt") is False
        assert validate_filename("a" * 256) is False  # Too long

    def test_validate_file_size(self):
        """Test file size validation"""
        max_size = 1024 * 1024  # 1MB
        assert validate_file_size(500, max_size) is True
        assert validate_file_size(max_size, max_size) is True
        assert validate_file_size(max_size + 1, max_size) is False
        assert validate_file_size(0, max_size) is False
