from django.apps import AppConfig


class TrackeaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'trackease'
    
    def ready(self):
       import trackease.signals