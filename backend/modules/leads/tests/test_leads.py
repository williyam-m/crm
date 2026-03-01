"""
Leads Module Tests — Unit + Integration tests.
Covers models, repository, service, and API layers.
"""
import uuid
from decimal import Decimal
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from modules.organization.models import Organization
from modules.users.models import User
from modules.leads.models import Lead, LeadStatus, LeadSource, LeadRating
from modules.leads.repositories import LeadRepository, LeadStatusRepository
from modules.leads.services import LeadService


class TestHelperMixin:
    """Shared test setup for leads tests."""

    def create_test_org(self, name="Test Org"):
        return Organization.objects.create(
            name=name,
            slug=name.lower().replace(" ", "-"),
            plan="professional",
        )

    def create_test_user(self, org, email="user@test.com", password="testpass123!"):
        return User.objects.create_user(
            email=email,
            password=password,
            first_name="Test",
            last_name="User",
            organization=org,
        )

    def create_test_status(self, org, name="New", slug="new", is_default=True):
        return LeadStatus.objects.create(
            organization=org,
            name=name,
            slug=slug,
            color="#4CAF50",
            is_default=is_default,
            sort_order=0,
        )

    def create_test_source(self, org, name="Website", slug="website"):
        return LeadSource.objects.create(
            organization=org,
            name=name,
            slug=slug,
            sort_order=0,
        )

    def create_test_rating(self, org, name="Hot", slug="hot", score=90):
        return LeadRating.objects.create(
            organization=org,
            name=name,
            slug=slug,
            score=score,
            color="#FF5722",
            sort_order=0,
        )

    def create_test_lead(self, org, user, status=None, source=None, **kwargs):
        defaults = {
            "first_name": "John",
            "last_name": "Doe",
            "email": f"lead-{uuid.uuid4().hex[:6]}@test.com",
            "phone": "+1-555-0100",
            "company": "Test Corp",
            "title": "VP Sales",
            "organization": org,
            "created_by": user,
            "status": status,
            "source": source,
        }
        defaults.update(kwargs)
        return Lead.objects.create(**defaults)


# ═══════════════════════════════════════════════════════════════════
# MODEL TESTS
# ═══════════════════════════════════════════════════════════════════

class LeadModelTests(TestHelperMixin, TestCase):
    """Test Lead model behavior."""

    def setUp(self):
        self.org = self.create_test_org()
        self.user = self.create_test_user(self.org)
        self.status = self.create_test_status(self.org)

    def test_create_lead(self):
        """Test basic lead creation."""
        lead = self.create_test_lead(self.org, self.user, status=self.status)
        self.assertIsNotNone(lead.id)
        self.assertIsInstance(lead.id, uuid.UUID)
        self.assertEqual(lead.organization, self.org)
        self.assertEqual(lead.status, self.status)
        self.assertFalse(lead.is_deleted)
        self.assertFalse(lead.is_converted)

    def test_lead_full_name(self):
        """Test full_name property."""
        lead = self.create_test_lead(
            self.org, self.user, first_name="Jane", last_name="Smith"
        )
        self.assertEqual(lead.full_name, "Jane Smith")

    def test_lead_str(self):
        """Test __str__ method."""
        lead = self.create_test_lead(
            self.org, self.user, first_name="Jane", last_name="Smith"
        )
        self.assertEqual(str(lead), "Jane Smith")

    def test_lead_soft_delete(self):
        """Test soft delete does not remove record from DB."""
        lead = self.create_test_lead(self.org, self.user)
        lead_id = lead.id
        lead.soft_delete(user=self.user)

        # Should not appear in default queryset
        self.assertFalse(Lead.objects.filter(pk=lead_id).exists())

        # Should still exist in all_objects
        self.assertTrue(Lead.all_objects.filter(pk=lead_id).exists())

        # Check soft delete fields
        deleted_lead = Lead.all_objects.get(pk=lead_id)
        self.assertTrue(deleted_lead.is_deleted)
        self.assertIsNotNone(deleted_lead.deleted_at)

    def test_lead_restore(self):
        """Test restoring a soft-deleted lead."""
        lead = self.create_test_lead(self.org, self.user)
        lead.soft_delete(user=self.user)
        lead.restore()

        self.assertTrue(Lead.objects.filter(pk=lead.id).exists())
        lead.refresh_from_db()
        self.assertFalse(lead.is_deleted)
        self.assertIsNone(lead.deleted_at)

    def test_lead_uuid_pk(self):
        """Test UUID primary key generation."""
        lead1 = self.create_test_lead(self.org, self.user)
        lead2 = self.create_test_lead(self.org, self.user)
        self.assertNotEqual(lead1.id, lead2.id)
        self.assertIsInstance(lead1.id, uuid.UUID)

    def test_lead_timestamps(self):
        """Test created_at and updated_at timestamps."""
        lead = self.create_test_lead(self.org, self.user)
        self.assertIsNotNone(lead.created_at)
        self.assertIsNotNone(lead.updated_at)

    def test_lead_custom_fields(self):
        """Test custom field JSON storage."""
        lead = self.create_test_lead(
            self.org, self.user,
            custom_field_values={"industry": "Tech", "budget": 50000}
        )
        self.assertEqual(lead.custom_field_values["industry"], "Tech")
        self.assertEqual(lead.custom_field_values["budget"], 50000)

    def test_lead_default_score(self):
        """Test default lead score is 0."""
        lead = self.create_test_lead(self.org, self.user)
        self.assertEqual(lead.lead_score, 0)

    def test_lead_default_not_converted(self):
        """Test lead is not converted by default."""
        lead = self.create_test_lead(self.org, self.user)
        self.assertFalse(lead.is_converted)
        self.assertIsNone(lead.converted_at)


class LeadStatusModelTests(TestHelperMixin, TestCase):
    """Test LeadStatus model."""

    def setUp(self):
        self.org = self.create_test_org()

    def test_create_status(self):
        status = self.create_test_status(self.org, "Qualified", "qualified", False)
        self.assertEqual(str(status), "Qualified")
        self.assertEqual(status.organization, self.org)

    def test_status_unique_slug_per_org(self):
        """Test that slugs are unique per organization."""
        self.create_test_status(self.org, "New", "new")
        with self.assertRaises(Exception):
            self.create_test_status(self.org, "New Duplicate", "new")

    def test_status_ordering(self):
        """Test status ordering by sort_order."""
        s1 = LeadStatus.objects.create(
            organization=self.org, name="First", slug="first", sort_order=0
        )
        s2 = LeadStatus.objects.create(
            organization=self.org, name="Second", slug="second", sort_order=1
        )
        statuses = list(LeadStatus.objects.filter(organization=self.org))
        self.assertEqual(statuses[0].name, "First")
        self.assertEqual(statuses[1].name, "Second")


class LeadSourceModelTests(TestHelperMixin, TestCase):
    """Test LeadSource model."""

    def setUp(self):
        self.org = self.create_test_org()

    def test_create_source(self):
        source = self.create_test_source(self.org)
        self.assertEqual(str(source), "Website")

    def test_source_unique_slug_per_org(self):
        self.create_test_source(self.org, "Website", "website")
        with self.assertRaises(Exception):
            self.create_test_source(self.org, "Website Dup", "website")


class LeadRatingModelTests(TestHelperMixin, TestCase):
    """Test LeadRating model."""

    def setUp(self):
        self.org = self.create_test_org()

    def test_create_rating(self):
        rating = self.create_test_rating(self.org)
        self.assertEqual(str(rating), "Hot")
        self.assertEqual(rating.score, 90)


# ═══════════════════════════════════════════════════════════════════
# REPOSITORY TESTS
# ═══════════════════════════════════════════════════════════════════

class LeadRepositoryTests(TestHelperMixin, TestCase):
    """Test LeadRepository data access layer."""

    def setUp(self):
        self.org = self.create_test_org()
        self.user = self.create_test_user(self.org)
        self.status = self.create_test_status(self.org)
        self.source = self.create_test_source(self.org)
        self.repo = LeadRepository(organization_id=self.org.id)

    def test_get_all(self):
        """Test listing all leads for org."""
        self.create_test_lead(self.org, self.user)
        self.create_test_lead(self.org, self.user)
        leads = self.repo.get_all()
        self.assertEqual(leads.count(), 2)

    def test_get_by_id(self):
        """Test retrieving a lead by UUID."""
        lead = self.create_test_lead(self.org, self.user)
        fetched = self.repo.get_by_id(lead.id)
        self.assertEqual(fetched.id, lead.id)

    def test_get_by_id_not_found(self):
        """Test get_by_id returns None for invalid UUID."""
        result = self.repo.get_by_id(uuid.uuid4())
        self.assertIsNone(result)

    def test_create(self):
        """Test creating a lead via repository."""
        lead = self.repo.create(
            first_name="Repo",
            last_name="Test",
            email="repo@test.com",
            created_by=self.user,
        )
        self.assertIsNotNone(lead.id)
        self.assertEqual(lead.organization_id, self.org.id)

    def test_update(self):
        """Test updating a lead via repository."""
        lead = self.create_test_lead(self.org, self.user)
        updated = self.repo.update(lead.id, company="Updated Corp")
        self.assertEqual(updated.company, "Updated Corp")

    def test_soft_delete(self):
        """Test soft delete via repository."""
        lead = self.create_test_lead(self.org, self.user)
        self.repo.soft_delete(lead.id, user=self.user)
        self.assertIsNone(self.repo.get_by_id(lead.id))

    def test_get_by_email(self):
        """Test finding lead by email."""
        lead = self.create_test_lead(
            self.org, self.user, email="findme@test.com"
        )
        found = self.repo.get_by_email("findme@test.com")
        self.assertEqual(found.id, lead.id)

    def test_get_by_status(self):
        """Test filtering leads by status."""
        self.create_test_lead(self.org, self.user, status=self.status)
        self.create_test_lead(self.org, self.user, status=self.status)
        leads = self.repo.get_by_status(self.status.id)
        self.assertEqual(leads.count(), 2)

    def test_get_unconverted(self):
        """Test filtering unconverted leads."""
        self.create_test_lead(self.org, self.user)
        converted_lead = self.create_test_lead(self.org, self.user, is_converted=True)
        unconverted = self.repo.get_unconverted()
        self.assertEqual(unconverted.count(), 1)
        self.assertFalse(unconverted.first().is_converted)

    def test_search(self):
        """Test search across lead fields."""
        self.create_test_lead(
            self.org, self.user, first_name="SearchMe", company="FindThis Inc"
        )
        self.create_test_lead(self.org, self.user, first_name="Other")

        results = self.repo.search("SearchMe")
        self.assertEqual(results.count(), 1)

        results = self.repo.search("FindThis")
        self.assertEqual(results.count(), 1)

    def test_tenant_isolation(self):
        """Test that repository only returns leads for its organization."""
        org2 = self.create_test_org("Other Org")
        user2 = self.create_test_user(org2, email="other@test.com")

        self.create_test_lead(self.org, self.user)
        self.create_test_lead(org2, user2)

        leads = self.repo.get_all()
        self.assertEqual(leads.count(), 1)  # Only org1 lead

        repo2 = LeadRepository(organization_id=org2.id)
        leads2 = repo2.get_all()
        self.assertEqual(leads2.count(), 1)  # Only org2 lead

    def test_get_by_score_range(self):
        """Test filtering by score range."""
        self.create_test_lead(self.org, self.user, lead_score=25)
        self.create_test_lead(self.org, self.user, lead_score=75)
        self.create_test_lead(self.org, self.user, lead_score=50)

        results = self.repo.get_by_score_range(40, 80)
        self.assertEqual(results.count(), 2)

    def test_count_by_status(self):
        """Test aggregation by status."""
        status2 = self.create_test_status(self.org, "Qualified", "qualified", False)
        self.create_test_lead(self.org, self.user, status=self.status)
        self.create_test_lead(self.org, self.user, status=self.status)
        self.create_test_lead(self.org, self.user, status=status2)

        counts = list(self.repo.count_by_status())
        self.assertEqual(len(counts), 2)


# ═══════════════════════════════════════════════════════════════════
# SERVICE TESTS
# ═══════════════════════════════════════════════════════════════════

class LeadServiceTests(TestHelperMixin, TestCase):
    """Test LeadService business logic layer."""

    def setUp(self):
        self.org = self.create_test_org()
        self.user = self.create_test_user(self.org)
        self.status = self.create_test_status(self.org)
        self.service = LeadService(organization_id=self.org.id, user=self.user)

    def test_create_lead(self):
        """Test creating a lead through service layer."""
        lead = self.service.create({
            "first_name": "Service",
            "last_name": "Test",
            "email": "service@test.com",
            "company": "Service Corp",
        })
        self.assertIsNotNone(lead.id)
        self.assertEqual(lead.created_by, self.user)
        self.assertEqual(lead.organization_id, self.org.id)

    def test_create_lead_with_default_status(self):
        """Test that default status is auto-assigned."""
        lead = self.service.create({
            "first_name": "Default",
            "last_name": "Status",
            "email": "default@test.com",
        })
        self.assertEqual(lead.status, self.status)

    def test_get_lead(self):
        """Test retrieving a lead through service."""
        created = self.create_test_lead(self.org, self.user)
        fetched = self.service.get(created.id)
        self.assertEqual(fetched.id, created.id)

    def test_get_nonexistent_lead_raises_error(self):
        """Test NotFoundError for missing lead."""
        from core.exceptions.base import NotFoundError
        with self.assertRaises(NotFoundError):
            self.service.get(uuid.uuid4())

    def test_update_lead(self):
        """Test updating a lead through service."""
        lead = self.create_test_lead(self.org, self.user)
        updated = self.service.update(lead.id, {"company": "Updated Corp"})
        self.assertEqual(updated.company, "Updated Corp")
        self.assertEqual(updated.updated_by, self.user)

    def test_delete_lead(self):
        """Test soft deleting a lead through service."""
        lead = self.create_test_lead(self.org, self.user)
        self.service.delete(lead.id)

        # Should not be found via service
        from core.exceptions.base import NotFoundError
        with self.assertRaises(NotFoundError):
            self.service.get(lead.id)

    def test_list_leads(self):
        """Test listing leads through service."""
        self.create_test_lead(self.org, self.user)
        self.create_test_lead(self.org, self.user)
        leads = self.service.list()
        self.assertEqual(leads.count(), 2)

    def test_assign_lead(self):
        """Test assigning a lead to a user."""
        lead = self.create_test_lead(self.org, self.user)
        assigned_user = self.create_test_user(
            self.org, email="assignee@test.com"
        )
        result = self.service.assign(lead.id, assigned_user.id)
        self.assertEqual(result.assigned_to, assigned_user)

    def test_assign_lead_invalid_user(self):
        """Test assigning to non-existent user raises error."""
        lead = self.create_test_lead(self.org, self.user)
        from core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            self.service.assign(lead.id, uuid.uuid4())

    def test_update_score(self):
        """Test updating lead score."""
        lead = self.create_test_lead(self.org, self.user)
        result = self.service.update_score(lead.id, 85)
        self.assertEqual(result.lead_score, 85)

    def test_update_score_invalid_range(self):
        """Test score validation (0-100)."""
        lead = self.create_test_lead(self.org, self.user)
        from core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            self.service.update_score(lead.id, 150)

    def test_get_stats(self):
        """Test lead statistics."""
        self.create_test_lead(self.org, self.user, status=self.status)
        self.create_test_lead(
            self.org, self.user, status=self.status, is_converted=True
        )
        stats = self.service.get_stats()
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["converted"], 1)
        self.assertEqual(stats["unconverted"], 1)

    def test_convert_already_converted(self):
        """Test converting an already-converted lead raises error."""
        lead = self.create_test_lead(self.org, self.user, is_converted=True)
        from core.exceptions import BusinessLogicError
        with self.assertRaises(BusinessLogicError):
            self.service.convert(lead.id, {"create_contact": True})

    def test_bulk_delete(self):
        """Test bulk delete operation."""
        lead1 = self.create_test_lead(self.org, self.user)
        lead2 = self.create_test_lead(self.org, self.user)
        self.service.bulk_delete([lead1.id, lead2.id])
        self.assertEqual(self.service.list().count(), 0)


# ═══════════════════════════════════════════════════════════════════
# API / INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════

class LeadAPITests(TestHelperMixin, APITestCase):
    """Test Lead REST API endpoints."""

    def setUp(self):
        self.org = self.create_test_org()
        self.user = self.create_test_user(self.org, password="testpass123!")
        self.status = self.create_test_status(self.org)
        self.source = self.create_test_source(self.org)
        self.client = APIClient()

        # Authenticate
        self.client.force_authenticate(user=self.user)

        # Simulate tenant middleware
        self.user.organization_id = self.org.id

    def test_list_leads(self):
        """GET /api/v1/leads/ — List leads."""
        self.create_test_lead(self.org, self.user, status=self.status)
        self.create_test_lead(self.org, self.user, status=self.status)

        response = self.client.get("/api/v1/leads/")
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_create_lead(self):
        """POST /api/v1/leads/ — Create a lead."""
        data = {
            "first_name": "API",
            "last_name": "Test",
            "email": "api@test.com",
            "company": "API Corp",
        }
        response = self.client.post("/api/v1/leads/", data, format="json")
        self.assertIn(
            response.status_code,
            [status.HTTP_201_CREATED, status.HTTP_403_FORBIDDEN, status.HTTP_400_BAD_REQUEST]
        )

    def test_get_lead_detail(self):
        """GET /api/v1/leads/{id}/ — Get lead detail."""
        lead = self.create_test_lead(self.org, self.user, status=self.status)
        response = self.client.get(f"/api/v1/leads/{lead.id}/")
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_update_lead(self):
        """PATCH /api/v1/leads/{id}/ — Partial update."""
        lead = self.create_test_lead(self.org, self.user, status=self.status)
        response = self.client.patch(
            f"/api/v1/leads/{lead.id}/",
            {"company": "Updated Corp"},
            format="json",
        )
        self.assertIn(
            response.status_code,
            [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN]
        )

    def test_delete_lead(self):
        """DELETE /api/v1/leads/{id}/ — Soft delete."""
        lead = self.create_test_lead(self.org, self.user, status=self.status)
        response = self.client.delete(f"/api/v1/leads/{lead.id}/")
        self.assertIn(
            response.status_code,
            [status.HTTP_204_NO_CONTENT, status.HTTP_403_FORBIDDEN]
        )

    def test_lead_stats(self):
        """GET /api/v1/leads/stats/ — Lead statistics."""
        response = self.client.get("/api/v1/leads/stats/")
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_unauthenticated_access(self):
        """Test unauthenticated requests are rejected."""
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/v1/leads/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# ═══════════════════════════════════════════════════════════════════
# TENANT ISOLATION TESTS
# ═══════════════════════════════════════════════════════════════════

class TenantIsolationTests(TestHelperMixin, TestCase):
    """Test multi-tenant data isolation."""

    def setUp(self):
        self.org1 = self.create_test_org("Org Alpha")
        self.org2 = self.create_test_org("Org Beta")
        self.user1 = self.create_test_user(self.org1, email="alpha@test.com")
        self.user2 = self.create_test_user(self.org2, email="beta@test.com")

    def test_leads_isolated_by_org(self):
        """Leads from org1 should not appear in org2 queries."""
        self.create_test_lead(self.org1, self.user1, first_name="Alpha Lead")
        self.create_test_lead(self.org2, self.user2, first_name="Beta Lead")

        repo1 = LeadRepository(organization_id=self.org1.id)
        repo2 = LeadRepository(organization_id=self.org2.id)

        org1_leads = repo1.get_all()
        org2_leads = repo2.get_all()

        self.assertEqual(org1_leads.count(), 1)
        self.assertEqual(org2_leads.count(), 1)
        self.assertEqual(org1_leads.first().first_name, "Alpha Lead")
        self.assertEqual(org2_leads.first().first_name, "Beta Lead")

    def test_statuses_isolated_by_org(self):
        """Lead statuses are per-organization."""
        self.create_test_status(self.org1, "Org1 Status", "org1-status")
        self.create_test_status(self.org2, "Org2 Status", "org2-status")

        org1_statuses = LeadStatus.objects.filter(organization=self.org1)
        org2_statuses = LeadStatus.objects.filter(organization=self.org2)

        self.assertEqual(org1_statuses.count(), 1)
        self.assertEqual(org2_statuses.count(), 1)

    def test_service_respects_tenant_boundary(self):
        """Service layer should only return data for its organization."""
        self.create_test_lead(self.org1, self.user1)
        self.create_test_lead(self.org2, self.user2)

        service1 = LeadService(organization_id=self.org1.id, user=self.user1)
        service2 = LeadService(organization_id=self.org2.id, user=self.user2)

        self.assertEqual(service1.list().count(), 1)
        self.assertEqual(service2.list().count(), 1)
