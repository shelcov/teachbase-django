from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class UserLabelsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:userlabels', 'User labels')
    default_auto_field = 'django.db.models.BigAutoField'
