"""
Pipeline module — configurable sales pipelines and stages.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class Pipeline(UUIDModel, TimeStampedModel):
    """Pipeline entity — a configurable sales pipeline."""
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="pipelines",
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_default = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "pipeline"
        db_table = "crm_pipelines"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class PipelineStage(UUIDModel, TimeStampedModel):
    """Pipeline stage — configurable stages within a pipeline."""
    pipeline = models.ForeignKey(
        Pipeline,
        on_delete=models.CASCADE,
        related_name="stages",
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255)
    probability = models.IntegerField(default=0)  # 0-100
    color = models.CharField(max_length=7, default="#1976D2")
    is_active = models.BooleanField(default=True)
    is_won = models.BooleanField(default=False)
    is_lost = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "pipeline"
        db_table = "crm_pipeline_stages"
        unique_together = ["pipeline", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.pipeline.name} → {self.name}"
