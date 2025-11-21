from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin
from teachbase.django.models import get_model_or_none

from . import installed, models


_entity_stat_model = get_model_or_none('coursestats.UserCourseEntityStat')


class UserCourseSessionStatAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
    list_display = ['user', 'course_session', 'course', 'completed', 'success', 'progress_', 'percent_complete']
    list_display_links = ['user', 'course_session']
    list_filter = ['completed', 'success']
    search_fields = [
        'id', 'tb_id', 'user__tb_id', 'user__email', 'user__phone',
        'course_session__tb_id', 'course_session__course__tb_id'
    ]
    fields = [
        'id', 'tb_id', 'user', 'course', 'course_session', 'completed', 'success', 'time_spent',
        'score_with_percent', 'progress_with_percent', 'cert_file', 'last_activity', 'created_at', 'updated_at',
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'course_session', 'course_session__course')

    @admin.display(description=pgettext_lazy('model:courses.Course', 'Course'), ordering='course_session__course__name')
    def course(self, obj):
        return obj.course_session.course

    @admin.display(description=_('Progress'), ordering='progress')
    def progress_(self, obj):
        return obj.progress

    @admin.display(description=_('％ complete'), ordering='progress_percent')
    def percent_complete(self, obj):
        return obj.progress_percent

    @admin.display(description=_('User score'), ordering='score_percent')
    def score_with_percent(sefl, obj):
        return f'{obj.score} ({obj.score_percent}％)'

    @admin.display(description=_('User progress'), ordering='progress_percent')
    def progress_with_percent(sefl, obj):
        return f'{obj.progress} ({obj.progress_percent}％)'


if _entity_stat_model:
    from teachbase.django.admin import InlineTweaksMixin

    class UserCourseEntityStatInline(ReadonlyModelAdminMixin, HideDeletedMixin, InlineTweaksMixin, admin.TabularInline):
        model = _entity_stat_model
        fields = ['course_section', 'course_entity', 'completed', 'success', 'score_with_percent', 'effective']
        ordering = ['course_entity__section__position', 'course_entity__position', 'created_at']

        @admin.display(description=pgettext_lazy('model:courses.CourseSection', 'Course section'))
        def course_section(self, obj):
            return obj.course_entity.section

        @admin.display(description=_('User score'), ordering='score')
        def score_with_percent(sefl, obj):
            if obj.score is None:
                return '-'
            return f'{obj.score} ({obj.score_percent}%)'

        def get_queryset(self, request):
            return super().get_queryset(request).select_related(
                'course_entity', 'course_entity__section')

    UserCourseSessionStatAdmin.inlines = [UserCourseEntityStatInline]


if installed:
    admin.site.register(models.UserCourseSessionStat, UserCourseSessionStatAdmin)
