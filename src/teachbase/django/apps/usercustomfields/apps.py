from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class UserCustomFieldsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:usercustomfields', 'User custom fields')
    default_auto_field = 'django.db.models.BigAutoField'
