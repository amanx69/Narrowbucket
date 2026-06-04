from django.apps import AppConfig


class ProfileConfig(AppConfig):
    name = 'apps.Profile'
    
    def ready(self):
        import apps.Profile.signal
