from __future__ import annotations

from typing import TYPE_CHECKING, Type

from django.contrib import admin
from django.utils.formats import localize
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.models import get_model_or_none

from .utils import INVALID_VALUE


if TYPE_CHECKING:
    from django.contrib.admin.options import InlineModelAdmin

    from .models import UserCustomField


UserCustomFieldInline: Type[InlineModelAdmin[UserCustomField]] | None = None

_user_custom_field_model = get_model_or_none('usercustomfields.UserCustomField')

if _user_custom_field_model:
    from teachbase.django.admin import InlineTweaksMixin

    class _UserCustomFieldInline(ReadonlyModelAdminMixin, InlineTweaksMixin, admin.TabularInline):
        model = _user_custom_field_model
        fields = ['field_name', 'field_value', 'field_type']
        ordering = ['custom_field__position']

        @admin.display(description=_('Name'))
        def field_name(self, obj: UserCustomField):
            return obj.custom_field.name

        @admin.display(description=_('Type'))
        def field_type(self, obj: UserCustomField):
            return obj.custom_field.get_type_display()

        @admin.display(description=pgettext_lazy('Custom field', 'value'))
        def field_value(self, obj: UserCustomField):
            value = obj.get_value(raise_exception=False)
            if value is INVALID_VALUE:
                return value
            return localize(value)

        def get_queryset(self, request):
            return super().get_queryset(request).exclude(raw_value=None).select_related('user', 'custom_field')

    UserCustomFieldInline = _UserCustomFieldInline
