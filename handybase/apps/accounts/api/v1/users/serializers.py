from rest_framework import serializers
from handybase.apps.accounts.models import User

class UserListSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    is_active = serializers.BooleanField(source="is_active", read_only=True)
    created_at = serializers.DateTimeField(read_only=True)

class UserDetailSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    full_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    profile_image = serializers.CharField(required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, required=False)
    status = serializers.ChoiceField(
        choices=[User.STATUS_ACTIVE, User.STATUS_PENDING, User.STATUS_SUSPENDED],
        required=False
    )
    is_email_verified = serializers.BooleanField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

class UserUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(required=False)
    phone = serializers.CharField(required=False, allow_blank=True)
    profile_image = serializers.CharField(required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, required=False)
    status = serializers.ChoiceField(
        choices=[User.STATUS_ACTIVE, User.STATUS_PENDING, User.STATUS_SUSPENDED],
        required=False
    )
    is_email_verified = serializers.BooleanField(required=False)

    def update(self, instance, validated_data):
        """Apply validated fields to a MongoEngine Document and save."""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance