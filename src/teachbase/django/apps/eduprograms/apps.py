from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class EduProgramsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:eduprograms', 'Programs')
    default_auto_field = 'django.db.models.BigAutoField'
