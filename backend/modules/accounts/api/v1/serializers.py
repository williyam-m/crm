"""Accounts API Serializers."""
from rest_framework import serializers
from modules.accounts.models import Account, Industry, AccountType


class IndustrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Industry
        fields = ["id", "name", "slug"]


class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountType
        fields = ["id", "name", "slug"]


class AccountListSerializer(serializers.ModelSerializer):
    industry = IndustrySerializer(read_only=True)
    account_type = AccountTypeSerializer(read_only=True)

    class Meta:
        model = Account
        fields = ["id", "name", "phone", "website", "industry", "account_type",
                  "assigned_to", "annual_revenue", "created_at"]


class AccountDetailSerializer(serializers.ModelSerializer):
    industry = IndustrySerializer(read_only=True)
    account_type = AccountTypeSerializer(read_only=True)

    class Meta:
        model = Account
        fields = "__all__"
