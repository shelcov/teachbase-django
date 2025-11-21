from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdmin

from teachbase.django.admin import HideDeletedMixin

from . import installed, models


class LabelGroupAdmin(HideDeletedMixin, ReadonlyModelAdmin, add=True, delete=True):
    list_display = ['id', 'name', 'tb_id']
    list_display_links = ['id', 'name']
    search_fields = ['id', 'name', 'tb_id']
    fields = ['id', 'tb_id', 'name', 'created_at', 'updated_at']
    editable_fields = ['name']
    ordering = ['name']


class LabelAdmin(HideDeletedMixin, ReadonlyModelAdmin, add=True, delete=True):
    list_display = ['id', 'group', 'name', 'tb_id']
    list_display_links = ['id', 'group', 'name']
    list_filter = ['group']
    search_fields = ['id', 'tb_id', 'name']
    fields = ['id', 'tb_id', 'group', 'name', 'created_at', 'updated_at']
    editable_fields = ['group', 'name']
    ordering = ['group', 'name']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('group')


if installed:
    admin.site.register(models.LabelGroup, LabelGroupAdmin)
    admin.site.register(models.Label, LabelAdmin)
