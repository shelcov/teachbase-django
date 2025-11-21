from __future__ import annotations

from typing import TYPE_CHECKING, Type

from django.contrib import admin
from django.utils.translation import pgettext_lazy

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.models import get_model_or_none


if TYPE_CHECKING:
    from django.contrib.admin.options import InlineModelAdmin

    from .models import UserLabel


UserLabelInline: Type[InlineModelAdmin[UserLabel]] | None = None

_user_label_model = get_model_or_none('userlabels.UserLabel')

if _user_label_model:
    from teachbase.django.admin import InlineTweaksMixin

    class _UserLabelInline(ReadonlyModelAdminMixin, InlineTweaksMixin, admin.TabularInline):
        model = _user_label_model
        fields = ['group_name', 'label_name']
        ordering = ['label__group__name']

        @admin.display(description=pgettext_lazy('model:labels.LabelGroup', 'Group'))
        def group_name(self, obj):
            return obj.label.group.name

        @admin.display(description=pgettext_lazy('model:labels.Label', 'Subgroup'))
        def label_name(self, obj):
            return obj.label.name

        def get_queryset(self, request):
            return super().get_queryset(request).select_related('user', 'label', 'label__group')

    UserLabelInline = _UserLabelInline
