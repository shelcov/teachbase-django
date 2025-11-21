from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class EventsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:events', 'Events')
    default_auto_field = 'django.db.models.BigAutoField'
