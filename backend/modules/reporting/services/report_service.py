"""Reporting Service — execute and manage saved reports."""
import logging
from django.db.models import Count, Sum, Avg, Min, Max, Q
from django.utils.text import slugify
from core.services.base import BaseService
from core.exceptions import BusinessLogicError, NotFoundError
from modules.reporting.repositories import ReportRepository

logger = logging.getLogger("crm")

# Map module slugs to their models
MODULE_MODEL_MAP = {
    "leads": "modules.leads.models.Lead",
    "contacts": "modules.contacts.models.Contact",
    "accounts": "modules.accounts.models.Account",
    "deals": "modules.deals.models.Deal",
    "activities": "modules.activities.models.Activity",
}

AGGREGATION_MAP = {
    "count": Count,
    "sum": Sum,
    "avg": Avg,
    "min": Min,
    "max": Max,
}


class ReportService(BaseService):
    repository_class = ReportRepository

    def create(self, data: dict):
        """Create a saved report definition."""
        if "slug" not in data:
            data["slug"] = slugify(data.get("name", ""))
        return super().create(data)

    def execute_report(self, report_id):
        """Execute a saved report and return results."""
        report = self.get(report_id)
        return self._run_query(report)

    def execute_adhoc(self, config: dict):
        """Execute an ad-hoc report without saving."""
        return self._run_query_from_config(config)

    def _run_query(self, report):
        """Build and execute a queryset from a report definition."""
        config = {
            "module": report.module,
            "filters": report.filters,
            "columns": report.columns,
            "grouping": report.grouping,
            "sorting": report.sorting,
            "aggregations": report.aggregations,
        }
        return self._run_query_from_config(config)

    def _run_query_from_config(self, config):
        """Build queryset from raw config dict."""
        module_slug = config.get("module")
        model_path = MODULE_MODEL_MAP.get(module_slug)
        if not model_path:
            raise BusinessLogicError(f"Unknown module: {module_slug}")

        # Dynamically import the model
        parts = model_path.rsplit(".", 1)
        mod = __import__(parts[0], fromlist=[parts[1]])
        model = getattr(mod, parts[1])

        qs = model.objects.all()
        if self.organization_id and hasattr(model, "organization_id"):
            qs = qs.filter(organization_id=self.organization_id)

        # Apply filters
        filters = config.get("filters", {})
        if filters:
            qs = qs.filter(**filters)

        # Apply grouping + aggregations
        grouping = config.get("grouping", [])
        aggregations = config.get("aggregations", [])
        if grouping:
            qs = qs.values(*grouping)
            agg_kwargs = {}
            for agg in aggregations:
                func = AGGREGATION_MAP.get(agg.get("function", "count"))
                if func:
                    field = agg.get("field", "id")
                    alias = agg.get("alias", f"{agg['function']}_{field}")
                    agg_kwargs[alias] = func(field)
            if agg_kwargs:
                qs = qs.annotate(**agg_kwargs)

            # Sorting
            sorting = config.get("sorting", [])
            if sorting:
                qs = qs.order_by(*sorting)

            return list(qs)

        # Non-grouped: return flat data
        columns = config.get("columns", [])
        if columns:
            qs = qs.values(*columns)

        sorting = config.get("sorting", [])
        if sorting:
            qs = qs.order_by(*sorting)

        return list(qs[:1000])  # Safety limit

    def get_dashboard_stats(self):
        """Get high-level dashboard statistics across modules."""
        stats = {}
        for module_slug, model_path in MODULE_MODEL_MAP.items():
            try:
                parts = model_path.rsplit(".", 1)
                mod = __import__(parts[0], fromlist=[parts[1]])
                model = getattr(mod, parts[1])
                qs = model.objects.all()
                if self.organization_id and hasattr(model, "organization_id"):
                    qs = qs.filter(organization_id=self.organization_id)
                stats[module_slug] = {"total": qs.count()}
            except Exception:
                stats[module_slug] = {"total": 0}

        # Deal-specific stats
        try:
            from modules.deals.models import Deal
            deal_qs = Deal.objects.filter(organization_id=self.organization_id)
            stats["deals"]["won"] = deal_qs.filter(is_won=True).count()
            stats["deals"]["lost"] = deal_qs.filter(is_lost=True).count()
            total_revenue = deal_qs.filter(is_won=True).aggregate(total=Sum("amount"))
            stats["deals"]["total_revenue"] = float(total_revenue["total"] or 0)
        except Exception:
            pass

        return stats
