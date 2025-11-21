from __future__ import annotations

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin
from teachbase.django.apps.usercustomfields.admin import UserCustomFieldInline
from teachbase.django.apps.userlabels.admin import UserLabelInline

from . import installed, models


class UserAdmin(HideDeletedMixin, ReadonlyModelAdminMixin, BaseUserAdmin, add=True, delete=True):
    ordering = ['username']
    list_display = ['id', 'username', 'email', 'phone', 'first_name', 'last_name', 'tb_id']
    list_display_links = ['id', 'username']
    list_filter = ['is_superuser', 'is_staff', 'is_active']
    search_fields = ['id', 'first_name', 'last_name', 'email', 'phone', 'tb_id']
    fieldsets = (
        (None, {
            'fields': ['id', 'tb_id'],
        }),
        (_('Personal info'), {
            'fields': ['first_name', 'last_name', 'email', 'phone'],
        }),
        (_('Settings'), {
            'fields': ['role_id', 'is_active', 'is_staff', 'is_superuser'],
        }),
        (_('Important dates'), {
            'fields': ['created_at', 'updated_at', 'last_login'],
        }),
    )
    add_fieldsets = fieldsets
    inlines = []
    editable_fields = ['first_name', 'last_name', 'email', 'phone', 'role_id', 'is_active', 'is_staff', 'is_superuser']


if UserCustomFieldInline is not None:
    UserAdmin.inlines.append(UserCustomFieldInline)


if UserLabelInline is not None:
    UserAdmin.inlines.append(UserLabelInline)


if installed:
    admin.site.register(models.User, UserAdmin)
