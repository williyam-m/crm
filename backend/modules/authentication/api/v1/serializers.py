"""
Authentication API Serializers — JWT token customization.
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT serializer — includes user info in the token."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name
        if user.organization:
            token["organization_id"] = str(user.organization.id)
            token["organization_name"] = user.organization.name
        if user.role:
            token["role"] = user.role.slug
            token["is_admin"] = user.role.is_admin
        return token


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=10, write_only=True)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    organization_name = serializers.CharField(max_length=255, required=False)

    def validate_email(self, value):
        from modules.users.models import User
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value.lower()


class GoogleOAuthSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    id_token = serializers.CharField(required=False)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=10)


class UserProfileSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    avatar = serializers.ImageField(required=False)
    organization = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    preferences = serializers.JSONField(required=False)
    timezone = serializers.CharField(required=False)
    language = serializers.CharField(required=False)

    def get_organization(self, obj):
        if obj.organization:
            return {
                "id": str(obj.organization.id),
                "name": obj.organization.name,
                "slug": obj.organization.slug,
            }
        return None

    def get_role(self, obj):
        if obj.role:
            return {
                "id": str(obj.role.id),
                "name": obj.role.name,
                "slug": obj.role.slug,
                "is_admin": obj.role.is_admin,
            }
        return None
