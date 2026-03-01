"""
Core infrastructure tests — base models, repositories, services.
"""
import uuid
from django.test import TestCase

from modules.organization.models import Organization
from modules.users.models import User


class OrganizationModelTests(TestCase):
    """Test Organization model."""

    def test_create_organization(self):
        org = Organization.objects.create(
            name="Test Corp",
            slug="test-corp",
            plan="professional",
        )
        self.assertIsInstance(org.id, uuid.UUID)
        self.assertEqual(str(org), "Test Corp")
        self.assertTrue(org.is_active)

    def test_organization_defaults(self):
        org = Organization.objects.create(name="Default Org", slug="default-org")
        self.assertEqual(org.plan, "free")
        self.assertEqual(org.currency, "USD")
        self.assertEqual(org.timezone, "UTC")
        self.assertEqual(org.language, "en")
        self.assertEqual(org.max_users, 5)

    def test_organization_slug_unique(self):
        Organization.objects.create(name="Org 1", slug="unique-slug")
        with self.assertRaises(Exception):
            Organization.objects.create(name="Org 2", slug="unique-slug")


class UserModelTests(TestCase):
    """Test User model."""

    def test_create_user(self):
        user = User.objects.create_user(
            email="test@example.com",
            password="testpass123!",
            first_name="John",
            last_name="Doe",
        )
        self.assertIsInstance(user.id, uuid.UUID)
        self.assertEqual(user.email, "test@example.com")
        self.assertTrue(user.check_password("testpass123!"))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="admin123!",
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_user_full_name(self):
        user = User.objects.create_user(
            email="name@test.com",
            password="pass123!",
            first_name="Jane",
            last_name="Smith",
        )
        self.assertEqual(user.full_name, "Jane Smith")

    def test_user_full_name_fallback(self):
        user = User.objects.create_user(
            email="noname@test.com",
            password="pass123!",
        )
        self.assertEqual(user.full_name, "noname@test.com")

    def test_user_email_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="pass123!")

    def test_user_email_unique(self):
        User.objects.create_user(email="unique@test.com", password="pass123!")
        with self.assertRaises(Exception):
            User.objects.create_user(email="unique@test.com", password="other123!")

    def test_user_organization_link(self):
        org = Organization.objects.create(name="User Org", slug="user-org")
        user = User.objects.create_user(
            email="orguser@test.com",
            password="pass123!",
            organization=org,
        )
        self.assertEqual(user.organization, org)
        self.assertIn(user, org.users.all())

    def test_user_preferences_default(self):
        user = User.objects.create_user(
            email="prefs@test.com", password="pass123!"
        )
        self.assertEqual(user.preferences, {})
        self.assertEqual(user.timezone, "UTC")
        self.assertEqual(user.language, "en")
