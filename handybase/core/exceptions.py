"""
Custom application exceptions.
"""


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class UserNotFound(AuthenticationError):
    """Raised when a user is not found."""
    pass


class AccountSuspended(AuthenticationError):
    """Raised when a user account is suspended."""
    pass


class EmailNotVerified(AuthenticationError):
    """Raised when trying to login with unverified email."""
    pass
