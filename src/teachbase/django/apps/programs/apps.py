from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class ProgramsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:programs', 'Programs')
    default_auto_field = 'django.db.models.BigAutoField'
