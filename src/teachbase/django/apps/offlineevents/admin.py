from django.contrib import admin

from teachbase.goodies.django.admin import ReadonlyModelAdminMixin

from teachbase.django.admin import HideDeletedMixin, InlineTweaksMixin
from teachbase.django.models import get_model_or_none

from . import installed, models


_inlines = []
_offlineevents_stat_model = get_model_or_none('offlineevents.OfflineEventStat')
_offlineevents_participant_model = get_model_or_none('offlineevents.OfflineEventParticipant')


if _offlineevents_stat_model:
    class OfflineEventStatInline(
        ReadonlyModelAdminMixin, HideDeletedMixin,
            InlineTweaksMixin, admin.TabularInline):
        model = _offlineevents_stat_model
        fields = ['tb_id', 'user', 'attended', 'late', 'comment', 'score']

    _inlines.append(OfflineEventStatInline)

    class OfflineEventStatAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
        list_display = ['id', 'user', 'offline_event', 'attended', 'score']
        list_filter = ['attended', 'late']
        search_fields = [
            'id', 'tb_id', 'user__tb_id', 'user__email', 'user__phone',
            'offline_event__tb_id',
        ]
        fields = [
            'id', 'tb_id', 'user', 'offline_event', 'attended', 'score', 'comment', 'created_at',
            'updated_at', 'late'
        ]

        def get_queryset(self, request):
            return super().get_queryset(request).select_related('user', 'offline_event')


if _offlineevents_participant_model:
    class OfflineEventParticipantInline(ReadonlyModelAdminMixin,
                                        InlineTweaksMixin, admin.TabularInline):
        model = _offlineevents_participant_model
        fields = ['offline_event', 'user', 'role']

    _inlines.append(OfflineEventParticipantInline)

    class OfflineEventParticipantAdmin(ReadonlyModelAdminMixin, admin.ModelAdmin):
        list_display = ['id', 'offline_event', 'user', 'role']
        list_filter = ['offline_event']
        search_fields = [
            'id', 'offline_event__id', 'offline_event__tb_id',
            'user__tb_id', 'user__email', 'user__phone',
        ]
        fields = [
            'offline_event', 'user', 'role'
        ]


class OfflineEventAdmin(ReadonlyModelAdminMixin, HideDeletedMixin, admin.ModelAdmin):
    fields = [
        'id',
        'name',
        'description',
        'started_at',
        'finished_at',
        'participants_count',
        'max_score',
        'external_link',
        'owner',
        'finished',
        'created_at',
        'updated_at',
        'tb_id',
        'tb_deleted',
    ]
    search_fields = [
        'id', 'tb_id', 'name', 'description', 'owner__tb_id', 'owner__email', 'owner__phone',
    ]
    inlines = _inlines


if installed:
    if _offlineevents_participant_model:
        admin.site.register(models.OfflineEventParticipant, OfflineEventParticipantAdmin)
    if _offlineevents_stat_model:
        admin.site.register(models.OfflineEventStat, OfflineEventStatAdmin)
    admin.site.register(models.OfflineEvent, OfflineEventAdmin)
