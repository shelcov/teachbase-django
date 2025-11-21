from django.conf import settings


installed = __package__ in settings.INSTALLED_APPS


__all__ = ['installed']
