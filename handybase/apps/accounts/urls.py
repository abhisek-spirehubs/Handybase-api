from django.urls import path, include
from .api.v1.auth.views import GoogleLoginAPI
from . import views
from .api.v1.auth.views import GoogleLoginAPI

app_name = "accounts"

urlpatterns = [
    # Frontend pages
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("verify-email/", views.VerifyEmailView.as_view(), name="verify_email"),
    path("resend-verification/", views.ResendVerificationView.as_view(), name="resend_verification"),
    path("forgot-password/", views.ForgotPasswordView.as_view(), name="forgot_password"),
    path("reset-password/", views.ResetPasswordView.as_view(), name="reset_password"),
    path("change-password/", views.ChangePasswordView.as_view(), name="change_password"),
    path("profile/", views.ProfileView.as_view(), name="profile"),

    # REST API v1
    path("api/v1/", include("handybase.apps.accounts.api.v1.urls")),
    path("auth/google/", GoogleLoginAPI.as_view(), name="google_login"),
]