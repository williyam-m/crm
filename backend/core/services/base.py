"""
Base service layer — implements the Service Pattern.
Orchestrates business logic between repositories and external systems.
"""
import logging
from typing import Type, Optional
from uuid import UUID
from core.repositories.base import BaseRepository

logger = logging.getLogger("crm")


class BaseService:
    """
    Abstract service providing business-logic operations.
    Services call repositories — never the ORM directly.
    """

    repository_class: Type[BaseRepository] = None

    def __init__(self, organization_id: Optional[UUID] = None, user=None):
        self.organization_id = organization_id
        self.user = user
        self.repository = self.repository_class(organization_id=organization_id)

    def get(self, pk: UUID):
        obj = self.repository.get_by_id(pk)
        if obj is None:
            raise self._not_found_error(pk)
        return obj

    def list(self, filters: dict = None, ordering: list = None):
        return self.repository.get_all(filters=filters, ordering=ordering)

    def create(self, data: dict):
        if self.user:
            data["created_by"] = self.user
        obj = self.repository.create(**data)
        logger.info(
            "Created %s %s by user %s",
            self.repository.model.__name__,
            obj.pk,
            self.user,
        )
        return obj

    def update(self, pk: UUID, data: dict):
        if self.user:
            data["updated_by"] = self.user
        obj = self.repository.update(pk, **data)
        logger.info(
            "Updated %s %s by user %s",
            self.repository.model.__name__,
            pk,
            self.user,
        )
        return obj

    def delete(self, pk: UUID):
        obj = self.repository.soft_delete(pk, user=self.user)
        logger.info(
            "Soft-deleted %s %s by user %s",
            self.repository.model.__name__,
            pk,
            self.user,
        )
        return obj

    def restore(self, pk: UUID):
        return self.repository.restore(pk)

    def bulk_create(self, items: list):
        for item in items:
            if self.user:
                item["created_by"] = self.user
        return self.repository.bulk_create(items)

    def bulk_delete(self, pks: list):
        for pk in pks:
            self.repository.soft_delete(pk, user=self.user)

    def _not_found_error(self, pk):
        from core.exceptions.base import NotFoundError
        model_name = self.repository.model.__name__
        return NotFoundError(f"{model_name} with id {pk} not found.")
