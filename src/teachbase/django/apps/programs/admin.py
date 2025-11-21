from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin, InlineTweaksMixin
from teachbase.django.models import get_model_or_none

from . import installed, models


_program_session_model = get_model_or_none('programs.ProgramSession')
if _program_session_model:

    class ProgramSessionInline(ReadonlyModelAdminMixin, HideDeletedMixin, InlineTweaksMixin, admin.TabularInline):
        model = _program_session_model
        fields = ['course_session_id', 'tb_id', 'position', 'course_name']
        ordering = ['position']

        def tb_id(self, obj):
            return obj.course_session.tb_id

        def course_name(self, obj):
            return obj.course_session.course.name

    _inlines = [ProgramSessionInline]

else:
    _inlines = []


class ProgramAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
    list_display = ['id', 'name', 'tb_id']
    list_display_links = ['id', 'name']
    search_fields = ['id', 'name', 'tb_id']
    fields = [
        'id', 'tb_id', 'name', 'description', 'infinitely', 'program_navigation', 'navigation',
        'cover_image', 'thumb_image', 'bg_image', 'started_at', 'finished_at', 'finished',
    ]
    inlines = _inlines


if installed:
    admin.site.register(models.Program, ProgramAdmin)
