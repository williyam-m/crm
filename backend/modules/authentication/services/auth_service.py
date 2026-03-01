"""
Authentication Service — handles registration, login, OAuth flows.
"""
import logging
from django.utils.text import slugify
from django.db import transaction
from core.exceptions import ValidationError, AuthenticationError

logger = logging.getLogger("crm")


class AuthenticationService:
    """Orchestrates authentication flows."""

    @staticmethod
    @transaction.atomic
    def register(data: dict):
        """Register a new user + organization."""
        from modules.users.models import User
        from modules.organization.models import Organization
        from modules.authentication.models import Role

        email = data["email"].lower()
        password = data["password"]

        # Create organization if name provided
        org = None
        org_name = data.get("organization_name")
        if org_name:
            org = Organization.objects.create(
                name=org_name,
                slug=slugify(org_name),
            )
            # Create default roles for the organization
            admin_role = Role.objects.create(
                organization=org, name="Admin", slug="admin",
                is_admin=True, is_manager=True, is_default=False,
            )
            Role.objects.create(
                organization=org, name="Manager", slug="manager",
                is_admin=False, is_manager=True, is_default=False,
            )
            Role.objects.create(
                organization=org, name="User", slug="user",
                is_admin=False, is_manager=False, is_default=True,
            )
        else:
            admin_role = None

        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            organization=org,
            role=admin_role,
        )

        # Seed default data for the organization
        if org:
            AuthenticationService._seed_organization_defaults(org)

        logger.info("User registered: %s, org: %s", email, org)
        return user

    @staticmethod
    def _seed_organization_defaults(org):
        """Seed default lookup data for a new organization."""
        from modules.leads.models import LeadStatus, LeadSource
        from modules.pipeline.models import Pipeline, PipelineStage
        from modules.authentication.models import CRMModule, RoleModulePermission, Role
        import uuid

        # Default lead statuses
        for i, (name, slug, color, is_default) in enumerate([
            ("New", "new", "#2196F3", True),
            ("Contacted", "contacted", "#FF9800", False),
            ("Qualified", "qualified", "#4CAF50", False),
            ("Unqualified", "unqualified", "#F44336", False),
        ]):
            LeadStatus.objects.create(
                id=uuid.uuid4(), organization=org,
                name=name, slug=slug, color=color, is_default=is_default, sort_order=i,
            )

        # Default lead sources
        for i, (name, slug) in enumerate([
            ("Website", "website"), ("Referral", "referral"),
            ("Social Media", "social-media"), ("Email Campaign", "email-campaign"),
            ("Cold Call", "cold-call"), ("Other", "other"),
        ]):
            LeadSource.objects.create(
                id=uuid.uuid4(), organization=org, name=name, slug=slug, sort_order=i,
            )

        # Default pipeline
        pipeline = Pipeline.objects.create(
            organization=org, name="Sales Pipeline", slug="sales-pipeline",
            is_default=True,
        )
        for i, (name, slug, prob, color) in enumerate([
            ("Prospecting", "prospecting", 10, "#2196F3"),
            ("Qualification", "qualification", 25, "#03A9F4"),
            ("Proposal", "proposal", 50, "#FF9800"),
            ("Negotiation", "negotiation", 75, "#FF5722"),
            ("Closed Won", "closed-won", 100, "#4CAF50"),
            ("Closed Lost", "closed-lost", 0, "#F44336"),
        ]):
            PipelineStage.objects.create(
                pipeline=pipeline, name=name, slug=slug,
                probability=prob, color=color, sort_order=i,
                is_won=(slug == "closed-won"), is_lost=(slug == "closed-lost"),
            )

        # Default CRM modules
        modules_data = [
            ("Leads", "leads", "people", True),
            ("Contacts", "contacts", "contacts", True),
            ("Accounts", "accounts", "business", True),
            ("Deals", "deals", "handshake", True),
            ("Activities", "activities", "event", True),
            ("Notes", "notes", "note", True),
            ("Reports", "reports", "assessment", True),
            ("Settings", "settings_module", "settings", True),
        ]
        admin_role = Role.objects.filter(organization=org, slug="admin").first()
        for i, (name, slug, icon, is_system) in enumerate(modules_data):
            mod, _ = CRMModule.objects.get_or_create(
                slug=slug, defaults={"name": name, "icon": icon, "is_system": is_system, "sort_order": i},
            )
            if admin_role:
                RoleModulePermission.objects.get_or_create(
                    role=admin_role, module=mod,
                    defaults={
                        "can_create": True, "can_read": True,
                        "can_update": True, "can_delete": True,
                        "can_export": True, "can_import": True,
                        "can_bulk_update": True,
                    },
                )

    @staticmethod
    def handle_google_oauth(access_token, id_token=None):
        """Handle Google OAuth login/registration."""
        # This integrates with django-allauth social login
        # The actual OAuth flow is handled by allauth
        # This method handles post-OAuth user creation/linking
        logger.info("Google OAuth flow initiated")
        return {"message": "Use /accounts/google/login/ for OAuth flow"}
