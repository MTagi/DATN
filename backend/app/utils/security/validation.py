"""
Input Validation and Sanitization Utilities
Provides security functions to prevent XSS, injection attacks, and validate file uploads.
"""
from __future__ import annotations

import re
import magic
from typing import Optional
from fastapi import UploadFile, HTTPException, status
import bleach


# Allowed HTML tags for user content (very restrictive)
ALLOWED_HTML_TAGS = [
    'p', 'br', 'strong', 'em', 'u', 'ul', 'ol', 'li', 'span',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'blockquote', 'code', 'pre',
    'a',  # Links
]

ALLOWED_HTML_ATTRIBUTES = {
    'a': ['href', 'title', 'target'],
    'span': ['class'],
    'code': ['class'],
}

# Allowed file types for uploads
ALLOWED_IMAGE_MIMES = [
    'image/png',
    'image/jpeg',
    'image/jpg',
    'image/webp',
    'image/bmp',
]

ALLOWED_DOCUMENT_MIMES = [
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',  # .docx
    'application/msword',  # .doc
    'text/plain',
    'text/markdown',
]

# Max file sizes (in bytes)
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_DOCUMENT_SIZE = 50 * 1024 * 1024  # 50MB


def sanitize_html(content: str, strip: bool = True) -> str:
    """
    Sanitize HTML content to prevent XSS attacks.
    Removes dangerous tags and attributes.

    Args:
        content: HTML content to sanitize
        strip: If True, strip disallowed tags. If False, escape them.

    Returns:
        str: Sanitized HTML content
    """
    if not content:
        return ""

    return bleach.clean(
        content,
        tags=ALLOWED_HTML_TAGS,
        attributes=ALLOWED_HTML_ATTRIBUTES,
        strip=strip,
        strip_comments=True,
    )


def sanitize_text(content: str) -> str:
    """
    Sanitize plain text content.
    Removes all HTML tags and dangerous characters.

    Args:
        content: Text content to sanitize

    Returns:
        str: Sanitized text
    """
    if not content:
        return ""

    # Remove all HTML tags
    content = bleach.clean(content, tags=[], strip=True)

    # Remove null bytes and other dangerous characters
    content = content.replace('\x00', '')

    return content.strip()


def validate_email(email: str) -> bool:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        bool: True if valid email format
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_filename(filename: str) -> bool:
    """
    Validate filename for security.
    Prevents directory traversal and dangerous characters.

    Args:
        filename: Filename to validate

    Returns:
        bool: True if filename is safe
    """
    # Check for directory traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return False

    # Check for dangerous characters
    dangerous_chars = ['<', '>', ':', '"', '|', '?', '*', '\x00']
    if any(char in filename for char in dangerous_chars):
        return False

    # Check length
    if len(filename) > 255:
        return False

    return True


def validate_file_size(file_size: int, max_size: int) -> bool:
    """
    Validate file size.

    Args:
        file_size: Size in bytes
        max_size: Maximum allowed size in bytes

    Returns:
        bool: True if size is within limit
    """
    return 0 < file_size <= max_size


def detect_file_mime_type(file_content: bytes) -> str:
    """
    Detect actual MIME type from file content.
    Uses python-magic to read file headers.

    Args:
        file_content: First chunk of file bytes

    Returns:
        str: Detected MIME type
    """
    try:
        mime = magic.from_buffer(file_content, mime=True)
        return mime
    except Exception:
        return "application/octet-stream"


async def validate_image_upload(file: UploadFile) -> None:
    """
    Validate uploaded image file.
    Checks file type, size, and content.

    Args:
        file: Uploaded file

    Raises:
        HTTPException: If validation fails
    """
    # Validate filename
    if not validate_filename(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename. Filename contains dangerous characters."
        )

    # Read first chunk to detect MIME type
    content_chunk = await file.read(2048)
    await file.seek(0)  # Reset file pointer

    # Detect actual MIME type
    detected_mime = detect_file_mime_type(content_chunk)

    if detected_mime not in ALLOWED_IMAGE_MIMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_IMAGE_MIMES)}"
        )

    # Check file size
    file_content = await file.read()
    await file.seek(0)  # Reset file pointer

    if not validate_file_size(len(file_content), MAX_IMAGE_SIZE):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {MAX_IMAGE_SIZE / 1024 / 1024:.1f}MB"
        )


async def validate_document_upload(file: UploadFile) -> None:
    """
    Validate uploaded document file.
    Checks file type, size, and content.

    Args:
        file: Uploaded file

    Raises:
        HTTPException: If validation fails
    """
    # Validate filename
    if not validate_filename(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename. Filename contains dangerous characters."
        )

    # Read first chunk to detect MIME type
    content_chunk = await file.read(2048)
    await file.seek(0)

    # Detect actual MIME type
    detected_mime = detect_file_mime_type(content_chunk)

    if detected_mime not in ALLOWED_DOCUMENT_MIMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed types: PDF, DOCX, TXT, MD"
        )

    # Check file size
    file_content = await file.read()
    await file.seek(0)

    if not validate_file_size(len(file_content), MAX_DOCUMENT_SIZE):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {MAX_DOCUMENT_SIZE / 1024 / 1024:.1f}MB"
        )


def validate_question_content(content: str) -> str:
    """
    Validate and sanitize question content.
    Allows HTML for formatting but sanitizes dangerous content.

    Args:
        content: Question content (may contain HTML)

    Returns:
        str: Sanitized content

    Raises:
        HTTPException: If content is invalid
    """
    if not content or not content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question content cannot be empty"
        )

    # Sanitize HTML
    sanitized = sanitize_html(content)

    # Check length
    if len(sanitized) > 10000:  # 10k characters max
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question content too long (max 10,000 characters)"
        )

    return sanitized


def validate_answer_content(content: str) -> str:
    """
    Validate and sanitize answer content.

    Args:
        content: Answer content

    Returns:
        str: Sanitized content

    Raises:
        HTTPException: If content is invalid
    """
    if not content or not content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Answer content cannot be empty"
        )

    # Sanitize HTML
    sanitized = sanitize_html(content)

    # Check length
    if len(sanitized) > 1000:  # 1k characters max for answers
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Answer content too long (max 1,000 characters)"
        )

    return sanitized


def validate_search_query(query: str) -> str:
    """
    Validate and sanitize search query.
    Prevents SQL injection and other attacks.

    Args:
        query: Search query

    Returns:
        str: Sanitized query

    Raises:
        HTTPException: If query is invalid
    """
    if not query:
        return ""

    # Remove HTML tags
    sanitized = sanitize_text(query)

    # Check length
    if len(sanitized) > 500:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query too long (max 500 characters)"
        )

    # Remove potentially dangerous SQL patterns (defense in depth)
    dangerous_patterns = [
        r'--',  # SQL comment
        r';',   # Statement separator
        r'\bDROP\b',
        r'\bDELETE\b',
        r'\bUPDATE\b',
        r'\bINSERT\b',
        r'\bEXEC\b',
        r'\bUNION\b',
    ]

    for pattern in dangerous_patterns:
        if re.search(pattern, sanitized, re.IGNORECASE):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid search query"
            )

    return sanitized
