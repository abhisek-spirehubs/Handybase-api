"""
Custom middleware for MongoEngine authentication.
Replaces Django's AuthenticationMiddleware.
Reads user_id from the signed-cookie session and loads the MongoEngine User.
"""

from django.utils.functional import SimpleLazyObject


def _get_user(request):
    """Load the user from the session."""
    user_id = request.session.get("_auth_user_id")
    if not user_id:
        from handybase.apps.accounts.models import AnonymousUser
        return AnonymousUser()
    
    try:
        from handybase.apps.accounts.models import User
        user = User.objects(id=user_id).first()
        return user if user and user.is_active else _anonymous_user()
    except Exception:
        return _anonymous_user()


def _anonymous_user():
    """Return an anonymous user."""
    from handybase.apps.accounts.models import AnonymousUser
    return AnonymousUser()


class MongoAuthMiddleware:
    """
    Middleware to attach the MongoEngine User to the request.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = SimpleLazyObject(lambda: _get_user(request))
        return self.get_response(request)
