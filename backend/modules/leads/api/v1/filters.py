"""
Lead API Filters — query parameter filtering.
"""
import django_filters
from modules.leads.models import Lead


class LeadFilter(django_filters.FilterSet):
    """Filterset for lead list endpoint."""
    status = django_filters.UUIDFilter(field_name="status_id")
    source = django_filters.UUIDFilter(field_name="source_id")
    rating = django_filters.UUIDFilter(field_name="rating_id")
    assigned_to = django_filters.UUIDFilter(field_name="assigned_to_id")
    is_converted = django_filters.BooleanFilter()
    min_score = django_filters.NumberFilter(field_name="lead_score", lookup_expr="gte")
    max_score = django_filters.NumberFilter(field_name="lead_score", lookup_expr="lte")
    company = django_filters.CharFilter(lookup_expr="icontains")
    created_after = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Lead
        fields = [
            "status", "source", "rating", "assigned_to",
            "is_converted", "company",
        ]
