from django.urls import path, include

urlpatterns = [
    path("auth/", include("handybase.apps.accounts.api.v1.auth.urls")),
    path("users/", include("handybase.apps.accounts.api.v1.users.urls")),
]