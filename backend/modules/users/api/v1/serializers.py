"""Users API Serializers."""
from rest_framework import serializers
from modules.users.models import User


class UserListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    role_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "full_name", "phone",
                  "role", "role_name", "is_active", "date_joined"]

    def get_role_name(self, obj):
        return obj.role.name if obj.role else None


class UserDetailSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "full_name", "phone",
                  "avatar", "role", "is_active", "is_verified", "date_joined",
                  "preferences", "timezone", "language", "metadata",
                  "created_at", "updated_at"]
        read_only_fields = ["id", "email", "date_joined", "created_at", "updated_at"]
