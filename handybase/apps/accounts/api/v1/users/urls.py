from django.urls import path
from .views import (
    UserListView,
    UserDetailView,
    ProfileImageUploadView,
    ChangePasswordView,
    DeactivateAccountView,
    ProfileAPIView,
)

urlpatterns = [
    path("", UserListView.as_view(), name="api-v1-user-list"),
    # Specific action endpoints must come before the dynamic user_id path
    path("profile/image/upload/", ProfileImageUploadView.as_view(), name="api-v1-user-profile-image-upload"),
    path("change-password/", ChangePasswordView.as_view(), name="api-v1-user-change-password"),
    path("deactivate/", DeactivateAccountView.as_view(), name="api-v1-user-deactivate"),
    path("me/", ProfileAPIView.as_view(), name="api-v1-user-me"),
    path("<str:user_id>/", UserDetailView.as_view(), name="api-v1-user-detail"),
]