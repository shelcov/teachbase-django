from __future__ import annotations

from django import forms
from django.conf import settings


class HideDeletedMixin:

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if getattr(settings, 'TEACHBASE_ADMIN_HIDE_DELETED', True):
            return qs.filter(tb_deleted=False)
        return qs


class InlineTweaksMixin:

    @property
    def media(self) -> forms.Media:
        return super().media + forms.Media(css={'all': ['admin/css/inline_tweaks.css']})


class NestedInlineTweaksMixin:

    @property
    def media(self) -> forms.Media:
        return super().media + forms.Media(css={'all': ['admin/css/nested_inline_tweaks.css']})
