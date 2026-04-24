from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import NotFound, PermissionDenied

from handybase.apps.accounts.models import User
from handybase.apps.accounts.services import AccountService
from .serializers import UserListSerializer, UserDetailSerializer, UserUpdateSerializer

class UserListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if not request.user.is_admin:
            return Response({"detail": "Permission denied."}, status=403)
        users = User.objects.all()
        serializer = UserListSerializer(users, many=True)
        return Response(serializer.data)

class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, user_id):
        try:
            # Use MongoEngine lookup; `User` is a MongoEngine Document, not a Django model.
            user = User.objects.get(id=user_id)
        except Exception:
            # Any failure to locate the document is treated as 404
            raise NotFound(detail="User not found")
        return user

    def get(self, request, user_id):
        user = self.get_object(user_id)
        if not request.user.is_admin and user.id != request.user.id:
            return Response({"detail": "Permission denied."}, status=403)
        return Response(UserDetailSerializer(user).data)

    def patch(self, request, user_id):
        user = self.get_object(user_id)
        if request.user.is_admin:
            allowed = set(UserUpdateSerializer().fields.keys())
        elif user.id == request.user.id:
            allowed = {"full_name", "phone", "profile_image"}
        else:
            return Response({"detail": "Permission denied."}, status=403)

        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserUpdateSerializer(user, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserDetailSerializer(user).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, user_id):
        if not request.user.is_admin:
            return Response({"detail": "Permission denied."}, status=403)
        user = self.get_object(user_id)
        user.delete()
        return Response(status=204)

class ProfileImageUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        image_file = request.FILES.get('profile_image')
        if not image_file:
            return Response({"error": "No image provided"}, status=400)
        try:
            user = AccountService.update_profile_image(request.user, image_file)
            return Response({
                "message": "Profile image updated successfully",
                "profile_image_url": user.profile_image
            }, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=500)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')

        if not old_password or not new_password:
            return Response({'error': 'old_password and new_password are required'}, status=400)

        try:
            AccountService.change_password(user, old_password, new_password)
            return Response({'message': 'Password changed successfully'})
        except Exception as e:
            return Response({'error': str(e)}, status=400)


class DeactivateAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        try:
            AccountService.deactivate_account(user)
            # also clear session so they are logged out
            request.session.flush()
            return Response({'message': 'Account deactivated'})
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class ProfileAPIView(APIView):
    """API endpoint for the authenticated user to manage their own profile."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(UserDetailSerializer(user).data)

    def patch(self, request):
        user = request.user
        allowed = {"full_name", "phone", "profile_image"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserUpdateSerializer(user, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserDetailSerializer(user).data)
        return Response(serializer.errors, status=400)

    def delete(self, request):
        # Soft-delete the current user
        try:
            AccountService.deactivate_account(request.user)
            request.session.flush()
            return Response({'message': 'Account deactivated'}, status=200)
        except Exception as e:
            return Response({'error': str(e)}, status=500)