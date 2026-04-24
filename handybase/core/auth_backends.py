"""
Custom authentication backend for MongoEngine User model.
"""

from django.contrib.auth.backends import ModelBackend
from handybase.apps.accounts.models import User
from handybase.core.security import verify_password


class MongoAuthBackend(ModelBackend):
    """
    Authentication backend for MongoEngine User model.
    """

    def authenticate(self, request, email=None, password=None, **kwargs):
        """
        Authenticate a user by email and password.
        """
        if not email or not password:
            return None
        
        try:
            user = User.objects(email=email).first()
            if user and verify_password(password, user.password):
                return user
        except Exception:
            pass
        
        return None

    def get_user(self, user_id):
        """
        Retrieve a user by ID (string ObjectId for MongoDB).
        """
        try:
            return User.objects(id=user_id).first()
        except Exception:
            return None
