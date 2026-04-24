"""
Page views for the accounts app.
Handles authentication, user registration, password management, etc.
"""

import logging
from datetime import datetime, timezone, timedelta

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.conf import settings
from django.views import View

from handybase.apps.accounts.models import User
from handybase.apps.accounts.services import AccountService
from handybase.apps.accounts.services import AccountService
from handybase.core.exceptions import (
    UserNotFound,
    EmailNotVerified,
    AccountSuspended,
)
from handybase.core.utils.email import (
    send_verification_email,
    send_password_reset_email,
)
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from handybase.apps.accounts.services import AccountService

logger = logging.getLogger(__name__)


# ── Session helpers ───────────────────────────────────────────────────────────

def _login_user(request, user):
    """Write user ID into the signed-cookie session."""
    request.session.flush()
    request.session["_auth_user_id"] = str(user.id)
    request.session["_auth_user_role"] = user.role
    request.user = user


# ── View decorators (moved from apps.accounts.decorators) ─────────────────────
from functools import wraps


def login_required_mongo(func):
    """
    Redirect to login if the user is not authenticated.
    Works with both function-based and class-based views.
    """
    @wraps(func)
    def wrapper(view_or_self, request, *args, **kwargs):
        if not getattr(request.user, 'is_authenticated', False):
            return redirect(f"{settings.LOGIN_URL}?next={request.path}")
        return func(view_or_self, request, *args, **kwargs)
    return wrapper


def redirect_if_logged_in(func):
    """
    Redirect authenticated users away from guest-only pages.
    Works with both function-based and class-based views.
    """
    @wraps(func)
    def wrapper(view_or_self, request, *args, **kwargs):
        if getattr(request.user, 'is_authenticated', False):
            return redirect(settings.LOGIN_REDIRECT_URL)
        return func(view_or_self, request, *args, **kwargs)
    return wrapper


# ── Register ──────────────────────────────────────────────────────────────────

class RegisterView(View):
    """Handle user registration."""
    
    template = "accounts/register.html"

    @redirect_if_logged_in
    def get(self, request):
        return render(request, self.template)

    @redirect_if_logged_in
    def post(self, request):
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirm = request.POST.get("confirm_password", "")
        full_name = request.POST.get("full_name", "").strip()
        role = request.POST.get("role", User.ROLE_CLIENT)

        # Validate
        errors = {}
        if not email:
            errors["email"] = "Email is required."
        elif User.objects(email=email).first():
            errors["email"] = "An account with this email already exists."
        if len(password) < 8:
            errors["password"] = "Password must be at least 8 characters."
        if password != confirm:
            errors["confirm_password"] = "Passwords do not match."
        if role not in User.ROLE_CHOICES:
            role = User.ROLE_CLIENT

        if errors:
            return render(request, self.template, {"errors": errors, "form": request.POST})

        # Create user
        try:
            user = AccountService.create_user(email, password, full_name, role)
            
            # Send verification email
            token = user.email_verify_token
            link = f"{settings.SITE_URL}/verify-email/?token={token}"
            send_verification_email(user, link)
            
            messages.success(request, "Account created! Check your email to verify your account.")
            return redirect("accounts:login")
        except Exception as exc:
            logger.error(f"Registration error: {exc}")
            errors["__all__"] = "An error occurred during registration. Please try again."
            return render(request, self.template, {"errors": errors, "form": request.POST})


# ── Email Verification ────────────────────────────────────────────────────────

class VerifyEmailView(View):
    """Verify user email with token."""
    
    def get(self, request):
        token = request.GET.get("token", "")
        
        try:
            user = AccountService.verify_email(token)
            messages.success(request, "Email verified! You can now log in.")
            return redirect("accounts:login")
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("accounts:login")


# ── Login ─────────────────────────────────────────────────────────────────────

class LoginView(View):
    """Handle user login."""
    
    template = "accounts/login.html"

    @redirect_if_logged_in
    def get(self, request):
        return render(request, self.template)

    @redirect_if_logged_in
    def post(self, request):
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        try:
            user = AccountService.authenticate(email, password)
            _login_user(request, user)
            logger.info(f"✓ User logged in: {email}")
            return redirect("accounts:dashboard")
        except UserNotFound as exc:
            return render(request, self.template, {
                "error": str(exc),
                "form": request.POST,
            })
        except EmailNotVerified as exc:
            return render(request, self.template, {
                "error": str(exc),
                "form": request.POST,
            })
        except AccountSuspended as exc:
            return render(request, self.template, {
                "error": str(exc),
                "form": request.POST,
            })


# ── Logout ────────────────────────────────────────────────────────────────────

class LogoutView(View):
    """Handle user logout."""
    
    @login_required_mongo
    def post(self, request):
        request.session.flush()
        messages.success(request, "You have been logged out.")
        return redirect("accounts:login")


# ── Dashboard ─────────────────────────────────────────────────────────────────

class DashboardView(View):
    """User dashboard (protected)."""
    
    @login_required_mongo
    def get(self, request):
        return render(request, "accounts/dashboard.html", {"user": request.user})


class ProfileView(View):
    """User profile page where user can edit, change password, or delete (soft-delete) their account."""

    template = "accounts/profile.html"

    @login_required_mongo
    def get(self, request):
        return render(request, self.template, {"user": request.user})

    @login_required_mongo
    def post(self, request):
        # Simple form-based profile update (name, phone, profile_image handled elsewhere)
        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()

        user = request.user
        user.full_name = full_name
        user.phone = phone
        user.save()
        messages.success(request, "Profile updated.")
        return redirect('accounts:profile')


# ── Change Password ───────────────────────────────────────────────────────────

class ChangePasswordView(View):
    """Change password for authenticated user."""
    
    template = "accounts/change_password.html"

    @login_required_mongo
    def get(self, request):
        return render(request, self.template, {"user": request.user})

    @login_required_mongo
    def post(self, request):
        old = request.POST.get("old_password", "")
        new = request.POST.get("new_password", "")
        confirm = request.POST.get("confirm_password", "")

        user = request.user
        errors = {}

        if not check_password(old, user.password):
            errors["old_password"] = "Current password is incorrect."
        if len(new) < 8:
            errors["new_password"] = "Password must be at least 8 characters."
        if new != confirm:
            errors["confirm_password"] = "Passwords do not match."

        if errors:
            return render(request, self.template, {"errors": errors, "user": user})

        try:
            user = AccountService.change_password(user, old, new)
            messages.success(request, "Password changed successfully.")
            return redirect("accounts:dashboard")
        except ValueError as exc:
            errors["__all__"] = str(exc)
            return render(request, self.template, {"errors": errors, "user": user})


# ── Forgot Password ───────────────────────────────────────────────────────────

class ForgotPasswordView(View):
    """Request password reset."""
    
    template = "accounts/forgot_password.html"

    @redirect_if_logged_in
    def get(self, request):
        return render(request, self.template)

    @redirect_if_logged_in
    def post(self, request):
        email = request.POST.get("email", "").strip().lower()
        
        # Always show success — never reveal whether email exists
        user = AccountService.request_password_reset(email)
        if user:
            link = f"{settings.SITE_URL}/reset-password/?token={user.password_reset_token}"
            send_password_reset_email(user, link)
        
        messages.success(request, "If that email exists, a reset link has been sent.")
        return redirect("accounts:forgot_password")


# ── Resend Verification Email ─────────────────────────────────────────────────

class ResendVerificationView(View):
    """Resend verification email."""
    
    template = "accounts/resend_verification.html"

    @redirect_if_logged_in
    def get(self, request):
        return render(request, self.template)

    @redirect_if_logged_in
    def post(self, request):
        email = request.POST.get("email", "").strip().lower()
        
        # Always show the same message — don't leak account existence
        user = AccountService.resend_verification_email(email)
        if user:
            link = f"{settings.SITE_URL}/verify-email/?token={user.email_verify_token}"
            send_verification_email(user, link)
        
        messages.success(request, "If that email is registered and unverified, a new link has been sent.")
        return redirect("accounts:login")


# ── Reset Password ────────────────────────────────────────────────────────────

class ResetPasswordView(View):
    """Reset password with token."""
    
    template = "accounts/reset_password.html"

    def _get_valid_user(self, token):
        """Validate reset token and return user if valid."""
        if not token:
            return None
        user = User.objects(password_reset_token=token).first()
        if not user:
            return None
        if not user.password_reset_expires:
            return None
        if user.password_reset_expires < datetime.now(timezone.utc):
            return None
        return user

    @redirect_if_logged_in
    def get(self, request):
        token = request.GET.get("token", "")
        user = self._get_valid_user(token)
        if not user:
            messages.error(request, "This reset link is invalid or has expired.")
            return redirect("accounts:forgot_password")
        return render(request, self.template, {"token": token})

    @redirect_if_logged_in
    def post(self, request):
        token = request.POST.get("token", "")
        new = request.POST.get("new_password", "")
        confirm = request.POST.get("confirm_password", "")

        user = self._get_valid_user(token)
        if not user:
            messages.error(request, "This reset link is invalid or has expired.")
            return redirect("accounts:forgot_password")

        errors = {}
        if len(new) < 8:
            errors["new_password"] = "Password must be at least 8 characters."
        if new != confirm:
            errors["confirm_password"] = "Passwords do not match."

        if errors:
            return render(request, self.template, {"errors": errors, "token": token})

        try:
            AccountService.reset_password(token, new)
            messages.success(request, "Password reset successfully. Please log in.")
            return redirect("accounts:login")
        except ValueError as exc:
            errors["__all__"] = str(exc)
            return render(request, self.template, {"errors": errors, "token": token})
        


