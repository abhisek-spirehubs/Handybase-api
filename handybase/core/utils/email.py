"""
Email utilities for sending emails.
"""

import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)


def send_email(subject, message, recipient_list, html_message=None):
    """
    Send an email with the configured SMTP settings.
    
    Args:
        subject: Email subject
        message: Plain text body
        recipient_list: List of recipient emails
        html_message: Optional HTML body
    """
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            recipient_list,
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"✓ Email sent to {recipient_list}")
    except Exception as exc:
        logger.error(f"✗ Failed to send email to {recipient_list}: {exc}")
        raise


def send_verification_email(user, verification_link):
    """Send email verification link to user."""
    subject = "Verify your Handybase email"
    message = (
        f"Hi {user.full_name or user.email},\n\n"
        f"Click to verify your email:\n{verification_link}\n\n"
        f"This link expires in 24 hours.\n\n"
        f"— Handybase"
    )
    send_email(subject, message, [user.email])


def send_password_reset_email(user, reset_link):
    """Send password reset link to user."""
    subject = "Reset your Handybase password"
    message = (
        f"Hi {user.full_name or user.email},\n\n"
        f"Reset your password:\n{reset_link}\n\n"
        f"This link expires in 30 minutes.\n\n"
        f"— Handybase"
    )
    send_email(subject, message, [user.email])
