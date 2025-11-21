from django.apps import AppConfig
from django.utils.translation import pgettext_lazy


class CourseStatsConfig(AppConfig):
    name = __package__
    verbose_name = pgettext_lazy('app:coursestats', 'Course stats')
    default_auto_field = 'django.db.models.BigAutoField'
