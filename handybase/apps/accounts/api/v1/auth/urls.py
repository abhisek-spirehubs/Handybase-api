from django.urls import path
from .views import (
    RegisterAPIView, LoginAPIView, LogoutAPIView,
    VerifyEmailAPIView, ForgotPasswordAPIView, ResetPasswordAPIView,
)

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="api-v1-auth-register"),
    path("login/", LoginAPIView.as_view(), name="api-v1-auth-login"),
    path("logout/", LogoutAPIView.as_view(), name="api-v1-auth-logout"),
    path("verify-email/", VerifyEmailAPIView.as_view(), name="api-v1-auth-verify-email"),
    path("forgot-password/", ForgotPasswordAPIView.as_view(), name="api-v1-auth-forgot-password"),
    path("reset-password/", ResetPasswordAPIView.as_view(), name="api-v1-auth-reset-password"),
]