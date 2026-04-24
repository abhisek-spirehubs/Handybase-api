"""
User Document model using MongoEngine.
"""

from datetime import datetime, timezone
import mongoengine as me
from handybase.core.security import generate_token


class AnonymousUser:
    """Minimal anonymous user — mirrors Django's interface."""
    is_authenticated = False
    is_anonymous = True
    is_active = False

    def __str__(self):
        return "AnonymousUser"


class User(me.Document):
    """
    User document for MongoDB using MongoEngine.
    Handles authentication, roles, and account status.
    """
    
    # ── Role constants ─────────────────────────────────────────────────────────
    ROLE_ADMIN = "admin"
    ROLE_SERVICE_PROVIDER = "service_provider"
    ROLE_CLIENT = "client"
    ROLE_CHOICES = (ROLE_ADMIN, ROLE_SERVICE_PROVIDER, ROLE_CLIENT)

    # ── Status constants ───────────────────────────────────────────────────────
    STATUS_ACTIVE = "active"
    STATUS_PENDING = "pending"
    STATUS_SUSPENDED = "suspended"

    # ── Core fields ────────────────────────────────────────────────────────────
    email = me.EmailField(required=True, unique=True)
    password = me.StringField(required=True)
    full_name = me.StringField(max_length=150, default="")
    phone = me.StringField(max_length=20, default="")

    # ── Role & status ─────────────────────────────────────────────────────────
    role = me.StringField(choices=ROLE_CHOICES, default=ROLE_CLIENT)
    status = me.StringField(default=STATUS_PENDING)

    # ── Email verification ────────────────────────────────────────────────────
    is_email_verified = me.BooleanField(default=False)
    email_verify_token = me.StringField(default="")

    # ── Password reset ────────────────────────────────────────────────────────
    password_reset_token = me.StringField(default="")
    password_reset_expires = me.DateTimeField()

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    updated_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))

    meta = {
        "collection": "users",
        "indexes": [{"fields": ["email"], "unique": True}],
        "ordering": ["-created_at"],
    }

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        """Update the updated_at timestamp before saving."""
        self.updated_at = datetime.now(timezone.utc)
        return super().save(*args, **kwargs)

    # ── Django session interface (properties) ──────────────────────────────────
    @property
    def is_authenticated(self):
        """User is authenticated if they have an account."""
        return True

    @property
    def is_anonymous(self):
        """User is not anonymous."""
        return False

    @property
    def is_active(self):
        """User is active if their status is 'active'."""
        return self.status == self.STATUS_ACTIVE

    @property
    def is_admin(self):
        """User is admin if their role is 'admin'."""
        return self.role == self.ROLE_ADMIN

    # ── Methods ────────────────────────────────────────────────────────────────
    @staticmethod
    def generate_token():
        """Generate a secure random token for email verification/password reset."""
        return generate_token()
