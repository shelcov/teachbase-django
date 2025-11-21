from django.conf import settings
from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin, InlineTweaksMixin
from teachbase.django.models import get_model_or_none

from . import installed, models


_inlines = []
_inline_base_classes = [ReadonlyModelAdminMixin, HideDeletedMixin, InlineTweaksMixin]
_course_session_model = get_model_or_none('courses.CourseSession')
_course_section_model = get_model_or_none('courses.CourseSection')
_course_entity_model = get_model_or_none('courses.CourseEntity')
_nested_inline_installed = 'nested_inline' in settings.INSTALLED_APPS

if _nested_inline_installed:

    from nested_inline.admin import NestedModelAdmin, NestedTabularInline

    from teachbase.django.admin import NestedInlineTweaksMixin

    _base_cls = NestedModelAdmin
    _inline_base_classes.append(NestedInlineTweaksMixin)
    _inline_base_classes.append(NestedTabularInline)
    # https://github.com/s-block/django-nested-inline/issues/109
    _options = {'change': True}
else:
    _base_cls = admin.ModelAdmin
    _inline_base_classes.append(admin.TabularInline)
    _options = {}

if _course_section_model:

    class CourseSectionInline(*_inline_base_classes, **_options):
        model = _course_section_model
        fields = ['position', 'name', 'draft']

    if _course_entity_model and _nested_inline_installed:

        class CourseEntityInline(*_inline_base_classes, **_options):
            model = _course_entity_model
            fields = ['position', 'name', 'type']

        CourseSectionInline.inlines = [CourseEntityInline]

    _inlines.append(CourseSectionInline)

if _course_session_model:

    class CourseSessionInline(*_inline_base_classes, **_options):
        model = _course_session_model
        fields = ['name', 'tb_id', 'access_type', 'started_at', 'finished_at', 'finished']

    _inlines.append(CourseSessionInline)


class CourseAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, _base_cls, **_options):
    list_display = ['id', 'name', 'tb_id']
    list_display_links = ['id', 'name']
    search_fields = ['id', 'name', 'tb_id']
    fields = [
        'id', 'tb_id', 'name', 'description', 'cover_image', 'thumb_image', 'total_score', 'total_tasks',
        'duration', 'created_at', 'updated_at',
    ]
    inlines = _inlines
    ordering = ['-updated_at']


if installed:
    admin.site.register(models.Course, CourseAdmin)
