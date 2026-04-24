"""
Security utilities: password hashing, token generation, etc.
"""

import secrets
from django.contrib.auth.hashers import make_password, check_password


def generate_token(length=48):
    """Generate a cryptographically-secure random token."""
    return secrets.token_urlsafe(length)


def hash_password(password):
    """Hash a password using Django's default hasher."""
    return make_password(password)


def verify_password(password, hashed):
    """Verify a password against its hash."""
    return check_password(password, hashed)
