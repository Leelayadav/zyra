from django.apps import AppConfig


class ZyraConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "zyra"

    def ready(self):
        import zyra.signals
