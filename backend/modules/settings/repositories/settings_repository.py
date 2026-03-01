"""Settings Repository."""
from core.repositories.base import BaseRepository
from modules.settings.models import SystemSetting, ModuleConfiguration


class SystemSettingRepository(BaseRepository):
    model = SystemSetting
    cache_prefix = "system_settings"
    cache_ttl = 600

    def _base_queryset(self):
        """SystemSettings are global — no org scoping."""
        return self.model.objects.all()

    def get_by_key(self, key):
        return self._base_queryset().filter(key=key).first()

    def get_by_category(self, category):
        return self._base_queryset().filter(category=category)

    def get_public(self):
        return self._base_queryset().filter(is_public=True)


class ModuleConfigRepository(BaseRepository):
    model = ModuleConfiguration
    cache_prefix = "module_configs"
    cache_ttl = 600

    def get_by_module(self, module_id):
        return self._base_queryset().filter(module_id=module_id).first()

    def get_enabled(self):
        return self._base_queryset().filter(is_enabled=True)
