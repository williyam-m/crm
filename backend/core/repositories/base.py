"""
Generic repository base class — implements the Repository Pattern.
All module repositories extend this.
"""
from typing import Type, Optional
from uuid import UUID
from django.db import models, transaction
from django.core.cache import cache


class BaseRepository:
    """
    Abstract repository providing CRUD operations with:
    - Tenant scoping
    - Soft delete awareness
    - Caching hooks
    - Transaction support
    """

    model: Type[models.Model] = None
    cache_prefix: str = ""
    cache_ttl: int = 300  # 5 minutes

    def __init__(self, organization_id: Optional[UUID] = None):
        self.organization_id = organization_id

    def _base_queryset(self):
        """Return tenant-scoped queryset."""
        qs = self.model.objects.all()
        if self.organization_id and hasattr(self.model, "organization_id"):
            qs = qs.filter(organization_id=self.organization_id)
        return qs

    def get_by_id(self, pk: UUID):
        """Get a single record by UUID."""
        cache_key = self._cache_key(pk)
        cached = cache.get(cache_key)
        if cached:
            return cached
        try:
            obj = self._base_queryset().get(pk=pk)
            cache.set(cache_key, obj, self.cache_ttl)
            return obj
        except self.model.DoesNotExist:
            return None

    def get_all(self, filters: dict = None, ordering: list = None):
        """Get all records with optional filtering and ordering."""
        qs = self._base_queryset()
        if filters:
            qs = qs.filter(**filters)
        if ordering:
            qs = qs.order_by(*ordering)
        return qs

    def create(self, **kwargs):
        """Create a new record, scoped to current tenant."""
        if self.organization_id and hasattr(self.model, "organization_id"):
            kwargs.setdefault("organization_id", self.organization_id)
        with transaction.atomic():
            obj = self.model.objects.create(**kwargs)
        self._invalidate_list_cache()
        return obj

    def update(self, pk: UUID, **kwargs):
        """Update a record by UUID."""
        with transaction.atomic():
            obj = self._base_queryset().select_for_update().get(pk=pk)
            for key, value in kwargs.items():
                setattr(obj, key, value)
            obj.save()
        self._invalidate_cache(pk)
        return obj

    def soft_delete(self, pk: UUID, user=None):
        """Soft delete a record."""
        obj = self._base_queryset().get(pk=pk)
        obj.soft_delete(user=user)
        self._invalidate_cache(pk)
        return obj

    def hard_delete(self, pk: UUID):
        """Permanently delete a record."""
        with transaction.atomic():
            obj = self.model.all_objects.get(pk=pk)
            obj.delete()
        self._invalidate_cache(pk)

    def restore(self, pk: UUID):
        """Restore a soft-deleted record."""
        obj = self.model.all_objects.get(pk=pk)
        obj.restore()
        self._invalidate_cache(pk)
        return obj

    def bulk_create(self, objects_data: list):
        """Bulk create records."""
        if self.organization_id and hasattr(self.model, "organization_id"):
            for data in objects_data:
                data.setdefault("organization_id", self.organization_id)
        objs = [self.model(**data) for data in objects_data]
        with transaction.atomic():
            created = self.model.objects.bulk_create(objs)
        self._invalidate_list_cache()
        return created

    def bulk_update(self, pks: list, **kwargs):
        """Bulk update records."""
        with transaction.atomic():
            count = self._base_queryset().filter(pk__in=pks).update(**kwargs)
        for pk in pks:
            self._invalidate_cache(pk)
        return count

    def count(self, filters: dict = None):
        """Count records with optional filtering."""
        qs = self._base_queryset()
        if filters:
            qs = qs.filter(**filters)
        return qs.count()

    def exists(self, **kwargs):
        """Check if a record exists."""
        return self._base_queryset().filter(**kwargs).exists()

    # -----------------------------------------------------------------------
    # Cache helpers
    # -----------------------------------------------------------------------

    def _cache_key(self, pk):
        return f"{self.cache_prefix}:{self.organization_id}:{pk}"

    def _list_cache_key(self):
        return f"{self.cache_prefix}:list:{self.organization_id}"

    def _invalidate_cache(self, pk):
        cache.delete(self._cache_key(pk))
        self._invalidate_list_cache()

    def _invalidate_list_cache(self):
        cache.delete(self._list_cache_key())
