"""
Core test utilities — base test classes and factories for all module tests.
"""
import uuid
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient

from modules.organization.models import Organization
from modules.users.models import User


class BaseTestCase(TestCase):
    """Base test case with common setup for all tests."""

    def create_org(self, name="Test Organization", slug=None):
        """Create a test organization."""
        if slug is None:
            slug = f"test-org-{uuid.uuid4().hex[:8]}"
        return Organization.objects.create(
            name=name,
            slug=slug,
            plan="professional",
            max_users=50,
            max_records=100000,
            is_active=True,
        )

    def create_user(self, org=None, email=None, password="testpass123!", **kwargs):
        """Create a test user."""
        if email is None:
            email = f"user-{uuid.uuid4().hex[:6]}@test.com"
        defaults = {
            "first_name": "Test",
            "last_name": "User",
            "is_active": True,
        }
        defaults.update(kwargs)
        user = User.objects.create_user(
            email=email,
            password=password,
            organization=org,
            **defaults,
        )
        return user


class BaseAPITestCase(BaseTestCase, APITestCase):
    """Base API test case with authentication setup."""

    def setUp(self):
        super().setUp()
        self.org = self.create_org()
        self.user = self.create_user(org=self.org)
        self.api_client = APIClient()
        self.api_client.force_authenticate(user=self.user)

    def authenticate_as(self, user):
        """Switch authentication to a different user."""
        self.api_client.force_authenticate(user=user)

    def unauthenticate(self):
        """Remove authentication."""
        self.api_client.force_authenticate(user=None)
