from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdmin

from teachbase.django.admin import HideDeletedMixin

from . import installed, models


class CustomFieldAdmin(HideDeletedMixin, ReadonlyModelAdmin, add=True, delete=True):
    list_display = ['id', 'name', 'type', 'position', 'visible', 'editable', 'tb_id']
    list_display_links = ['id', 'name']
    list_filter = ['type', 'visible', 'editable']
    search_fields = ['id', 'name', 'tb_id']
    fields = ['id', 'tb_id', 'name', 'type', 'position', 'visible', 'editable']
    editable_fields = ['name', 'type', 'position', 'visible', 'editable']
    ordering = ['position', 'name']


if installed:
    admin.site.register(models.CustomField, CustomFieldAdmin)
