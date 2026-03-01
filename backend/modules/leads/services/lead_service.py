"""
Leads Service — business logic layer for lead operations.
"""
import logging
from django.utils import timezone
from core.services.base import BaseService
from core.exceptions import ValidationError, BusinessLogicError
from modules.leads.repositories import LeadRepository, LeadStatusRepository

logger = logging.getLogger("crm")


class LeadService(BaseService):
    repository_class = LeadRepository

    def create(self, data: dict):
        """Create a lead with business rules."""
        # Auto-assign default status if not provided
        if "status" not in data or data.get("status") is None:
            status_repo = LeadStatusRepository(self.organization_id)
            default_status = status_repo.get_default()
            if default_status:
                data["status"] = default_status

        return super().create(data)

    def convert(self, lead_id, conversion_data: dict):
        """
        Convert a lead to Contact + Account + Deal.
        This is a core business operation with multiple steps.
        """
        lead = self.get(lead_id)

        if lead.is_converted:
            raise BusinessLogicError("Lead is already converted.")

        from modules.contacts.services import ContactService
        from modules.accounts.services import AccountService
        from modules.deals.services import DealService

        contact = None
        account = None
        deal = None

        # Create Account if requested
        if conversion_data.get("create_account"):
            account_service = AccountService(self.organization_id, self.user)
            account = account_service.create({
                "name": lead.company or lead.full_name,
                "phone": lead.phone,
                "website": lead.website,
                "billing_street": lead.street,
                "billing_city": lead.city,
                "billing_state": lead.state,
                "billing_zip": lead.zip_code,
                "billing_country": lead.country,
                "annual_revenue": lead.annual_revenue,
                "number_of_employees": lead.number_of_employees,
            })

        # Create Contact
        if conversion_data.get("create_contact", True):
            contact_service = ContactService(self.organization_id, self.user)
            contact = contact_service.create({
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "email": lead.email,
                "phone": lead.phone,
                "mobile": lead.mobile,
                "title": lead.title,
                "account": account,
                "street": lead.street,
                "city": lead.city,
                "state": lead.state,
                "zip_code": lead.zip_code,
                "country": lead.country,
            })

        # Create Deal if requested
        if conversion_data.get("create_deal"):
            deal_service = DealService(self.organization_id, self.user)
            deal = deal_service.create({
                "name": conversion_data.get("deal_name", f"Deal - {lead.full_name}"),
                "amount": conversion_data.get("deal_amount"),
                "closing_date": conversion_data.get("closing_date"),
                "account": account,
                "contact": contact,
            })

        # Mark lead as converted
        update_data = {
            "is_converted": True,
            "converted_at": timezone.now(),
            "converted_contact": contact,
            "converted_account": account,
            "converted_deal": deal,
        }
        self.repository.update(lead_id, **update_data)

        logger.info("Lead %s converted by user %s", lead_id, self.user)

        return {
            "lead": lead,
            "contact": contact,
            "account": account,
            "deal": deal,
        }

    def assign(self, lead_id, user_id):
        """Assign a lead to a user."""
        from modules.users.models import User
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise ValidationError(f"User {user_id} not found.")

        return self.update(lead_id, {"assigned_to": user})

    def update_score(self, lead_id, score):
        """Update lead score."""
        if not 0 <= score <= 100:
            raise ValidationError("Lead score must be between 0 and 100.")
        return self.update(lead_id, {"lead_score": score})

    def get_stats(self):
        """Get lead statistics for the dashboard."""
        repo = self.repository
        return {
            "total": repo.count(),
            "unconverted": repo.count({"is_converted": False}),
            "converted": repo.count({"is_converted": True}),
            "by_status": list(repo.count_by_status()),
        }
