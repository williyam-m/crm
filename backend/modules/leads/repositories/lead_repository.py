"""
Leads Repository — data access layer for leads.
"""
from django.db import models
from core.repositories.base import BaseRepository
from modules.leads.models import Lead, LeadStatus, LeadSource, LeadRating


class LeadRepository(BaseRepository):
    model = Lead
    cache_prefix = "leads"
    cache_ttl = 300

    def get_by_email(self, email):
        return self._base_queryset().filter(email=email).first()

    def get_by_status(self, status_id):
        return self._base_queryset().filter(status_id=status_id)

    def get_assigned_to(self, user_id):
        return self._base_queryset().filter(assigned_to_id=user_id)

    def get_unconverted(self):
        return self._base_queryset().filter(is_converted=False)

    def get_converted(self):
        return self._base_queryset().filter(is_converted=True)

    def get_by_score_range(self, min_score, max_score):
        return self._base_queryset().filter(
            lead_score__gte=min_score, lead_score__lte=max_score
        )

    def search(self, query):
        return self._base_queryset().filter(
            models.Q(first_name__icontains=query)
            | models.Q(last_name__icontains=query)
            | models.Q(email__icontains=query)
            | models.Q(company__icontains=query)
        )

    def count_by_status(self):
        from django.db.models import Count
        return (
            self._base_queryset()
            .values("status__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )


class LeadStatusRepository(BaseRepository):
    model = LeadStatus
    cache_prefix = "lead_statuses"
    cache_ttl = 600

    def get_default(self):
        return self._base_queryset().filter(is_default=True).first()


class LeadSourceRepository(BaseRepository):
    model = LeadSource
    cache_prefix = "lead_sources"
    cache_ttl = 600


class LeadRatingRepository(BaseRepository):
    model = LeadRating
    cache_prefix = "lead_ratings"
    cache_ttl = 600
