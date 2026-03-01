"""
Base DTO validators — input validation layer before hitting the service.
"""
from rest_framework import serializers


class BaseDTO(serializers.Serializer):
    """
    Base Data Transfer Object — validates input before it reaches the service layer.
    DTOs are NOT tied to models — they validate the shape of incoming data.
    """

    def validate_and_extract(self):
        """Validate and return cleaned data dict."""
        self.is_valid(raise_exception=True)
        return self.validated_data


class CreateDTO(BaseDTO):
    """Base DTO for create operations."""
    pass


class UpdateDTO(BaseDTO):
    """Base DTO for update operations — all fields optional."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields optional for partial updates
        for field in self.fields.values():
            field.required = False


class BulkOperationDTO(BaseDTO):
    """DTO for bulk operations."""
    ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=100,
    )
