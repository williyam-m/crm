"""Contacts API Serializers."""
from rest_framework import serializers
from modules.contacts.models import Contact


class ContactListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    account_name = serializers.SerializerMethodField()

    class Meta:
        model = Contact
        fields = ["id", "first_name", "last_name", "full_name", "email",
                  "phone", "title", "account", "account_name",
                  "assigned_to", "created_at"]

    def get_account_name(self, obj):
        return obj.account.name if obj.account else None


class ContactDetailSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Contact
        fields = "__all__"
