from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class CustomFieldsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:customfields', 'Custom fields')
    default_auto_field = 'django.db.models.BigAutoField'
