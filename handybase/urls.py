"""
Main URL router for the Django project.
"""

# NOTE: include the accounts app under the "accounts/" prefix so legacy
# paths like /accounts/api/v1/... continue to work. Also keep the root
# dashboard route for convenience by including the same urls at "".
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("accounts/", include("handybase.apps.accounts.urls")),
    # keep root routes available as before (dashboard at / or /dashboard/)
    path("", include("handybase.apps.accounts.urls")),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
