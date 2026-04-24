from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate, login, logout
from django.conf import settings

from handybase.apps.accounts.services import AccountService
from handybase.core.utils.email import send_verification_email, send_password_reset_email
from .serializers import (
    RegisterSerializer, LoginSerializer, VerifyEmailSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer,
)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class RegisterAPIView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            user = AccountService.create_user(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
                full_name=serializer.validated_data.get("full_name", ""),
                role=serializer.validated_data.get("role", User.ROLE_CLIENT),
            )
            link = f"{settings.SITE_URL}/verify-email/?token={user.email_verify_token}"
            send_verification_email(user, link)
            return Response({"detail": "Account created. Check email to verify."}, status=201)
        except Exception as e:
            return Response({"detail": str(e)}, status=400)

class LoginAPIView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        user = authenticate(request, username=serializer.validated_data["email"],
                            password=serializer.validated_data["password"])
        if not user:
            return Response({"detail": "Invalid email or password."}, status=401)
        if not user.is_email_verified:
            return Response({"detail": "Please verify your email first."}, status=403)
        if not user.is_active:
            return Response({"detail": "Account suspended."}, status=403)
        login(request, user)
        return Response({"id": str(user.id), "email": user.email, "full_name": user.full_name, "role": user.role})

class LogoutAPIView(APIView):
    def post(self, request):
        logout(request)
        return Response({"detail": "Logged out."})

class VerifyEmailAPIView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            AccountService.verify_email(serializer.validated_data["token"])
            return Response({"detail": "Email verified."})
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)

class ForgotPasswordAPIView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        user = AccountService.request_password_reset(serializer.validated_data["email"].lower())
        if user:
            link = f"{settings.SITE_URL}/reset-password/?token={user.password_reset_token}"
            send_password_reset_email(user, link)
        return Response({"detail": "If the email exists, a reset link has been sent."})

class ResetPasswordAPIView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            AccountService.reset_password(serializer.validated_data["token"],
                                          serializer.validated_data["new_password"])
            return Response({"detail": "Password reset successfully."})
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        


class GoogleLoginAPI(APIView):
    """Handles Google GIS Login/Signup"""
    
    def post(self, request):
        token = request.data.get('credential')
        if not token:
            return Response({"error": "No token provided"}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            # Verify token and get/create user
            user = AccountService.verify_and_login(token)
            
            # Manually log the user into the Django session
            request.session.flush()
            request.session["_auth_user_id"] = str(user.id)
            request.session["_auth_user_role"] = user.role
            
            return Response({"message": "Successfully logged in"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_401_UNAUTHORIZED)