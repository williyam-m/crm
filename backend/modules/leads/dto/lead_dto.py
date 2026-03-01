"""
Lead DTOs — input validation before reaching the service layer.
"""
from rest_framework import serializers
from core.dto import CreateDTO, UpdateDTO


class LeadCreateDTO(CreateDTO):
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    mobile = serializers.CharField(max_length=20, required=False, allow_blank=True)
    company = serializers.CharField(max_length=255, required=False, allow_blank=True)
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    status_id = serializers.UUIDField(required=False)
    source_id = serializers.UUIDField(required=False)
    rating_id = serializers.UUIDField(required=False)
    assigned_to_id = serializers.UUIDField(required=False)
    street = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    state = serializers.CharField(max_length=100, required=False, allow_blank=True)
    zip_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    annual_revenue = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    number_of_employees = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    lead_score = serializers.IntegerField(required=False, min_value=0, max_value=100)
    custom_field_values = serializers.JSONField(required=False)


class LeadUpdateDTO(UpdateDTO):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    mobile = serializers.CharField(max_length=20, required=False, allow_blank=True)
    company = serializers.CharField(max_length=255, required=False, allow_blank=True)
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    status_id = serializers.UUIDField(required=False)
    source_id = serializers.UUIDField(required=False)
    rating_id = serializers.UUIDField(required=False)
    assigned_to_id = serializers.UUIDField(required=False)
    street = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    state = serializers.CharField(max_length=100, required=False, allow_blank=True)
    zip_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    annual_revenue = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    number_of_employees = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    lead_score = serializers.IntegerField(required=False, min_value=0, max_value=100)
    custom_field_values = serializers.JSONField(required=False)


class LeadConvertDTO(CreateDTO):
    create_contact = serializers.BooleanField(default=True)
    create_account = serializers.BooleanField(default=False)
    create_deal = serializers.BooleanField(default=False)
    deal_name = serializers.CharField(max_length=255, required=False)
    deal_amount = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    closing_date = serializers.DateField(required=False)
