"""
Common MongoEngine base document for shared fields and helpers.

Provides:
- created_at, updated_at timestamps
- is_deleted, deleted_at for soft-delete
- soft_delete(), restore(), hard_delete()
- active_objects() class helper to return non-deleted documents
"""
from datetime import datetime, timezone
import mongoengine as me


class BaseDocument(me.Document):
    """Abstract base document with common fields and helpers."""

    created_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    updated_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    is_deleted = me.BooleanField(default=False)
    deleted_at = me.DateTimeField()

    meta = {"abstract": True}

    def save(self, *args, **kwargs):
        # update timestamp on each save
        self.updated_at = datetime.now(timezone.utc)
        return super().save(*args, **kwargs)

    def soft_delete(self):
        """Mark document as deleted without removing it from DB."""
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)
        self.save()

    def restore(self):
        """Restore a soft-deleted document."""
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    def hard_delete(self):
        """Permanently remove the document from the database."""
        return super().delete()

    @classmethod
    def active_objects(cls):
        """Return a QuerySet filtered to exclude soft-deleted documents."""
        return cls.objects(is_deleted=False)
"""Common MongoEngine base document utilities used across the project.

Provides a BaseDocument with timestamps and soft-delete helpers.
"""

from datetime import datetime, timezone
import mongoengine as me


class BaseDocument(me.Document):
    """Abstract base document with common fields and helpers.

    Fields:
      - created_at: creation timestamp
      - updated_at: last update timestamp
      - is_deleted: soft-delete flag
      - deleted_at: timestamp when soft-deleted

    Methods:
      - soft_delete(): mark as deleted
      - restore(): unmark deleted
      - hard_delete(): permanent delete
    """

    created_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    updated_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    is_deleted = me.BooleanField(default=False)
    deleted_at = me.DateTimeField()

    meta = {
        "abstract": True,
    }

    def save(self, *args, **kwargs):
        self.updated_at = datetime.now(timezone.utc)
        return super().save(*args, **kwargs)

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)
        self.save()

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    def hard_delete(self):
        return super().delete()

    @classmethod
    def active_objects(cls):
        """Return a queryset limited to non-deleted documents."""
        return cls.objects(is_deleted=False)
