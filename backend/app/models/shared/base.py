"""
Shared model helpers.
"""
from __future__ import annotations

import uuid


def generate_uuid() -> str:
    """Generate a UUID string for model IDs."""
    return str(uuid.uuid4())
