"""
Management command to seed initial/demo data.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
import uuid


class Command(BaseCommand):
    help = "Seed database with initial configuration and demo data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo", action="store_true",
            help="Also create demo organization with sample data.",
        )

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

        self._seed_system_settings()
        self._seed_crm_modules()

        if options["demo"]:
            self._seed_demo_data()

        self.stdout.write(self.style.SUCCESS("Database seeded successfully."))

    def _seed_system_settings(self):
        """Seed default system settings."""
        from modules.settings.models import SystemSetting

        defaults = [
            ("platform_name", {"value": "CRM Platform"}, "branding", True),
            ("platform_tagline", {"value": "Manage your business relationships"}, "branding", True),
            ("default_currency", {"value": "USD"}, "general", True),
            ("default_timezone", {"value": "UTC"}, "general", True),
            ("default_date_format", {"value": "YYYY-MM-DD"}, "general", True),
            ("max_file_upload_mb", {"value": 10}, "limits", False),
            ("enable_email_integration", {"value": True}, "features", False),
            ("enable_custom_fields", {"value": True}, "features", False),
            ("enable_audit_log", {"value": True}, "features", False),
            ("enable_api_rate_limiting", {"value": True}, "features", False),
        ]

        for key, value, category, is_public in defaults:
            SystemSetting.objects.get_or_create(
                key=key,
                defaults={
                    "value": value,
                    "category": category,
                    "is_public": is_public,
                    "description": key.replace("_", " ").title(),
                },
            )
        self.stdout.write("  ✓ System settings seeded")

    def _seed_crm_modules(self):
        """Seed CRM module definitions."""
        from modules.authentication.models import CRMModule

        modules = [
            ("Leads", "leads", "people", True, 0),
            ("Contacts", "contacts", "contacts", True, 1),
            ("Accounts", "accounts", "business", True, 2),
            ("Deals", "deals", "handshake", True, 3),
            ("Activities", "activities", "event", True, 4),
            ("Notes", "notes", "note", True, 5),
            ("Email", "emails", "email", True, 6),
            ("Reports", "reports", "assessment", True, 7),
            ("Pipelines", "pipeline", "linear_scale", True, 8),
            ("Custom Fields", "custom_fields", "tune", True, 9),
            ("Settings", "settings_module", "settings", True, 10),
        ]

        for name, slug, icon, is_system, sort_order in modules:
            CRMModule.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "icon": icon,
                    "is_system": is_system,
                    "sort_order": sort_order,
                },
            )
        self.stdout.write("  ✓ CRM modules seeded")

    def _seed_demo_data(self):
        """Create a demo organization with sample data."""
        from modules.organization.models import Organization
        from modules.users.models import User
        from modules.authentication.models import Role
        from modules.authentication.services.auth_service import AuthenticationService

        # Check if demo org exists
        if Organization.objects.filter(slug="demo-company").exists():
            self.stdout.write("  ⓘ Demo organization already exists, skipping.")
            return

        # Register demo user (which creates org + roles + defaults)
        user = AuthenticationService.register({
            "email": "admin@demo.com",
            "password": "DemoPass123!",
            "first_name": "Demo",
            "last_name": "Admin",
            "organization_name": "Demo Company",
        })

        org = user.organization

        # Create sample leads
        from modules.leads.models import Lead, LeadStatus, LeadSource

        default_status = LeadStatus.objects.filter(organization=org, is_default=True).first()
        web_source = LeadSource.objects.filter(organization=org, slug="website").first()

        sample_leads = [
            {"first_name": "John", "last_name": "Smith", "email": "john@example.com",
             "company": "Acme Corp", "phone": "+1234567890", "lead_score": 85},
            {"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com",
             "company": "Globex Inc", "phone": "+1234567891", "lead_score": 72},
            {"first_name": "Bob", "last_name": "Johnson", "email": "bob@example.com",
             "company": "Initech", "phone": "+1234567892", "lead_score": 45},
            {"first_name": "Alice", "last_name": "Williams", "email": "alice@example.com",
             "company": "Umbrella Corp", "phone": "+1234567893", "lead_score": 91},
            {"first_name": "Charlie", "last_name": "Brown", "email": "charlie@example.com",
             "company": "Stark Industries", "phone": "+1234567894", "lead_score": 60},
        ]

        for lead_data in sample_leads:
            Lead.objects.create(
                organization=org,
                created_by=user,
                status=default_status,
                source=web_source,
                **lead_data,
            )

        # Create sample accounts
        from modules.accounts.models import Account
        acme = Account.objects.create(
            organization=org, created_by=user,
            name="Acme Corporation", website="https://acme.example.com",
            phone="+1234567890", annual_revenue=5000000,
        )

        # Create sample contacts
        from modules.contacts.models import Contact
        Contact.objects.create(
            organization=org, created_by=user,
            first_name="John", last_name="Smith",
            email="john@acme.example.com", account=acme,
        )

        # Create sample deal
        from modules.deals.models import Deal
        from modules.pipeline.models import Pipeline, PipelineStage

        pipeline = Pipeline.objects.filter(organization=org, is_default=True).first()
        stage = PipelineStage.objects.filter(pipeline=pipeline).first() if pipeline else None

        Deal.objects.create(
            organization=org, created_by=user,
            name="Acme Enterprise Deal", amount=150000,
            pipeline=pipeline, stage=stage,
            account=acme, assigned_to=user,
        )

        self.stdout.write(self.style.SUCCESS(
            "  ✓ Demo data created (admin@demo.com / DemoPass123!)"
        ))
