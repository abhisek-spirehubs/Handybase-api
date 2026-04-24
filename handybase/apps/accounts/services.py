"""
Business logic and service layer for accounts.
"""

import logging
from datetime import datetime, timezone, timedelta
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings

from handybase.apps.accounts.models import User
from handybase.core.exceptions import (
    UserNotFound,
    EmailNotVerified,
    AccountSuspended,
)
from handybase.core.utils.email import (
    send_verification_email,
    send_password_reset_email,
)
import uuid
import os
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from django.conf import settings
from handybase.apps.accounts.models import User
from django.contrib.auth.hashers import make_password
import uuid

logger = logging.getLogger(__name__)


class AccountService:
    """Service for account operations."""

    @staticmethod
    def create_user(email, password, full_name="", role=User.ROLE_CLIENT):
        """
        Create a new user account.
        
        Args:
            email: User email (must be unique)
            password: Plain text password (will be hashed)
            full_name: User's full name
            role: User role (admin, service_provider, client)
        
        Returns:
            Created User object
        
        Raises:
            ValidationError if email already exists
        """
        if User.objects(email=email).first():
            raise ValueError(f"Email {email} already registered.")
        
        token = User.generate_token()
        user = User(
            email=email,
            password=make_password(password),
            full_name=full_name,
            role=role,
            status=User.STATUS_PENDING,
            is_email_verified=False,
            email_verify_token=token,
        )
        user.save()
        logger.info(f"✓ New user created: {email}")
        return user

    @staticmethod
    def authenticate(email, password):
        """
        Authenticate a user by email and password.
        
        Args:
            email: User email
            password: Plain text password
        
        Returns:
            User object if authentication succeeds
        
        Raises:
            UserNotFound: if email doesn't exist
            EmailNotVerified: if email not verified
            AccountSuspended: if account suspended
        """
        user = User.objects(email=email.lower()).first()
        
        if not user or not check_password(password, user.password):
            raise UserNotFound("Invalid email or password.")
        
        if not user.is_email_verified:
            raise EmailNotVerified("Please verify your email before logging in.")
        
        if not user.is_active:
            raise AccountSuspended("Your account has been suspended.")
        
        logger.info(f"✓ User authenticated: {email}")
        return user

    @staticmethod
    def verify_email(token):
        """
        Verify user email with a token.
        
        Args:
            token: Email verification token
        
        Returns:
            User object if verification succeeds
        
        Raises:
            ValueError if token is invalid or expired
        """
        if not token:
            raise ValueError("Invalid verification link.")
        
        user = User.objects(email_verify_token=token).first()
        if not user:
            raise ValueError("Invalid or expired verification link.")
        
        user.is_email_verified = True
        user.status = User.STATUS_ACTIVE
        user.email_verify_token = ""
        user.save()
        
        logger.info(f"✓ Email verified: {user.email}")
        return user

    @staticmethod
    def request_password_reset(email):
        """
        Request a password reset link.
        
        Args:
            email: User email
        
        Returns:
            User object if email exists, None otherwise
        """
        user = User.objects(email=email.lower()).first()
        
        # Always return True for security (don't leak email existence)
        if not user or not user.is_email_verified:
            return None
        
        token = User.generate_token()
        user.password_reset_token = token
        user.password_reset_expires = datetime.now(timezone.utc) + timedelta(minutes=30)
        user.save()
        
        logger.info(f"✓ Password reset requested: {email}")
        return user

    @staticmethod
    def reset_password(token, new_password):
        """
        Reset password with a valid token.
        
        Args:
            token: Password reset token
            new_password: New password (plain text)
        
        Returns:
            User object if reset succeeds
        
        Raises:
            ValueError if token invalid or expired
        """
        if not token:
            raise ValueError("Invalid reset link.")
        
        user = User.objects(password_reset_token=token).first()
        if not user:
            raise ValueError("Invalid or expired reset link.")
        
        if not user.password_reset_expires:
            raise ValueError("Invalid or expired reset link.")
        
        if user.password_reset_expires < datetime.now(timezone.utc):
            raise ValueError("This reset link has expired.")
        
        user.password = make_password(new_password)
        user.password_reset_token = ""
        user.password_reset_expires = None
        user.save()
        
        logger.info(f"✓ Password reset successful: {user.email}")
        return user

    @staticmethod
    def change_password(user, old_password, new_password):
        """
        Change password for authenticated user.
        
        Args:
            user: User object
            old_password: Current password (plain text)
            new_password: New password (plain text)
        
        Returns:
            Updated User object
        
        Raises:
            ValueError if old password incorrect
        """
        if not check_password(old_password, user.password):
            raise ValueError("Current password is incorrect.")
        
        user.password = make_password(new_password)
        user.save()
        
        logger.info(f"✓ Password changed: {user.email}")
        return user

    @staticmethod
    def deactivate_account(user):
        """
        Soft-deactivate a user account by setting status to suspended.
        Returns the updated user object.
        """
        user.status = User.STATUS_SUSPENDED
        # Optionally mark email as unverified or perform other housekeeping
        user.is_email_verified = False
        user.save()
        logger.info(f"✓ Account deactivated: {user.email}")
        return user

    @staticmethod
    def resend_verification_email(email):
        """
        Resend verification email if account unverified.
        
        Args:
            email: User email
        
        Returns:
            User object if email sent, None otherwise
        """
        user = User.objects(email=email.lower()).first()
        
        # Always return True for security (don't leak email existence)
        if not user or user.is_email_verified:
            return None
        
        token = User.generate_token()
        user.email_verify_token = token
        user.save()
        
        logger.info(f"✓ Verification email resent: {email}")
        return user
    

    @staticmethod
    def update_profile_image(user, image_file):
        """
        Upload and update user profile image.
        """
        # Generate a unique, safe filename
        ext = image_file.name.split('.')[-1]
        filename = f"profile_images/{str(user.id)}_{uuid.uuid4().hex[:8]}.{ext}"
        
        # Save file using Django's storage (works locally or with AWS S3 automatically)
        path = default_storage.save(filename, ContentFile(image_file.read()))
        
        # Update user document with the new URL
        user.profile_image = default_storage.url(path)
        user.save()
        
        logger.info(f"✓ Profile image updated for: {user.email}")
        return user


    @staticmethod
    def verify_and_login(token):
        try:
            # 1. Verify the token with Google
            idinfo = id_token.verify_oauth2_token(
                token, 
                google_requests.Request(), 
                settings.GOOGLE_OAUTH_CLIENT_ID
            )

            email = idinfo.get('email').lower()
            full_name = idinfo.get('name', '')
            
            # 2. Check if user exists in MongoDB
            user = User.objects(email=email).first()
            
            # 3. If not, create a new user automatically!
            if not user:
                random_pwd = make_password(uuid.uuid4().hex)
                user = User(
                    email=email,
                    full_name=full_name,
                    password=random_pwd,
                    role='client',
                    status='active',
                    is_email_verified=True
                )
                user.save()
            
            return user
            
        except ValueError:
            raise Exception("Invalid Google Token")