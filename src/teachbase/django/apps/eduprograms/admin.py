from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin, InlineTweaksMixin
from teachbase.django.models import get_model_or_none

from . import installed, models


_inlines = []
_inline_base_classes = (ReadonlyModelAdminMixin, HideDeletedMixin, InlineTweaksMixin, admin.TabularInline)
_program_item_model = get_model_or_none('eduprograms.EduProgramItem')
_program_session_model = get_model_or_none('eduprograms.EduProgramSession')
_program_session_item_model = get_model_or_none('eduprograms.EduProgramSessionItem')

if _program_item_model:

    class EduProgramItemInline(*_inline_base_classes):
        model = _program_item_model
        fields = ['position', 'name', 'type']

    _inlines.append(EduProgramItemInline)

if _program_session_model:

    class EduProgramSessionInline(*_inline_base_classes):
        model = _program_session_model
        fields = ['name', 'started_at', 'finished_at', 'state']

    _inlines.append(EduProgramSessionInline)

    class EduProgramSessionAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
        list_display = ['id', 'name', 'program', 'state', 'tb_id']
        list_display_links = ['id', 'name']
        search_fields = ['id', 'name', 'tb_id']
        fields = ['id', 'tb_id', 'name', 'program', 'started_at', 'finished_at', 'navigation', 'state', 'access_type']

    if _program_session_item_model:

        class EduProgramSessionItemInline(*_inline_base_classes):
            model = _program_session_item_model
            fields = ['position', 'name', 'type']

        EduProgramSessionAdmin.inlines = [EduProgramSessionItemInline]


class EduProgramAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
    list_display = ['id', 'name', 'tb_id']
    list_display_links = ['id', 'name']
    search_fields = ['id', 'name', 'tb_id']
    fields = [
        'id', 'tb_id', 'name', 'archived', 'icon_image', 'thumb_image', 'bg_image', 'success_score', 'total_score',
        'created_at', 'updated_at',
    ]
    inlines = _inlines
    ordering = ['-updated_at']


if installed:
    admin.site.register(models.EduProgram, EduProgramAdmin)
    if _program_session_model:
        admin.site.register(models.EduProgramSession, EduProgramSessionAdmin)
