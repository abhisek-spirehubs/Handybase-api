"""
Context processors for the project.
"""


def auth_user(request):
    """
    Inject the authenticated user into all template contexts.
    Allows templates to access {{ user.full_name }}, {{ user.role }}, etc.
    """
    return {"user": request.user}
