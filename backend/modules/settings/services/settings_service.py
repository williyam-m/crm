"""Settings Service — system and module configuration management."""
import logging
from django.core.cache import cache
from core.services.base import BaseService
from modules.settings.repositories import SystemSettingRepository, ModuleConfigRepository

logger = logging.getLogger("crm")

SETTINGS_CACHE_KEY = "system_settings_all"
SETTINGS_CACHE_TTL = 600


class SystemSettingService(BaseService):
    repository_class = SystemSettingRepository

    def get_setting(self, key, default=None):
        """Get a single setting value by key, with caching."""
        cache_key = f"setting:{key}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        repo = self.repository
        setting = repo.get_by_key(key)
        if setting:
            cache.set(cache_key, setting.value, SETTINGS_CACHE_TTL)
            return setting.value
        return default

    def set_setting(self, key, value, category="general", description=""):
        """Create or update a system setting."""
        from modules.settings.models import SystemSetting
        setting, created = SystemSetting.objects.update_or_create(
            key=key,
            defaults={
                "value": value,
                "category": category,
                "description": description,
            },
        )
        cache.delete(f"setting:{key}")
        cache.delete(SETTINGS_CACHE_KEY)
        logger.info("System setting %s %s by %s", key, "created" if created else "updated", self.user)
        return setting

    def get_all_settings(self, category=None):
        """Get all system settings, optionally filtered by category."""
        if category:
            return list(self.repository.get_by_category(category))
        return list(self.repository.get_all())

    def get_public_settings(self):
        """Get settings that are exposed to the frontend."""
        return list(self.repository.get_public())


class ModuleConfigService(BaseService):
    repository_class = ModuleConfigRepository

    def get_enabled_modules(self):
        """Get enabled modules for the organization."""
        return self.repository.get_enabled().select_related("module")

    def toggle_module(self, module_id, enabled: bool):
        """Enable or disable a module for the organization."""
        from modules.settings.models import ModuleConfiguration
        config, created = ModuleConfiguration.objects.update_or_create(
            organization_id=self.organization_id,
            module_id=module_id,
            defaults={"is_enabled": enabled},
        )
        logger.info(
            "Module %s %s for org %s by %s",
            module_id, "enabled" if enabled else "disabled",
            self.organization_id, self.user,
        )
        return config

    def update_module_settings(self, module_id, settings_data: dict):
        """Update module-specific configuration."""
        from modules.settings.models import ModuleConfiguration
        config, created = ModuleConfiguration.objects.update_or_create(
            organization_id=self.organization_id,
            module_id=module_id,
            defaults={"settings": settings_data},
        )
        return config
