from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.client import types as ct

from teachbase.django.models import (
    MappedChoices, created_at_field, teachbase_deleted_field, teachbase_id_field, updated_at_field,
)

from . import installed


class OfflineEvent(models.Model):
    class AccessType(MappedChoices, mapped=ct.OfflineEvent.AccessType):
        PRIVY = 'privy', pgettext_lazy('OfflineEvent access type', 'privy')
        AUTHORIZED = 'authorized', pgettext_lazy('OfflineEvent access type', 'authorized')

    name = models.CharField(_('Name'), max_length=255, db_index=True)
    description = models.TextField(_('Description'), blank=True, null=True)
    started_at = models.DateTimeField(_('Started at'), blank=True, null=True)
    finished_at = models.DateTimeField(_('Finished at'), blank=True, null=True)
    participants_count = models.IntegerField(_('Participates count'), default=0)
    max_score = models.IntegerField(_('Max score'), default=0, null=True, blank=True)
    external_link = models.URLField(_('External link'), blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE, null=True, blank=True
    )
    access_type = models.CharField(
        _('Access type'),
        max_length=32, choices=AccessType.choices)
    finished = models.BooleanField(_('Finished'), default=False)
    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:offlineevents.OfflineEvents', 'Offline event')
        verbose_name_plural = pgettext_lazy('model:offlineevents.OfflineEvents', 'Offline events')


class OfflineEventStat(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    offline_event = models.ForeignKey(
        'offlineevents.OfflineEvent',
        verbose_name=pgettext_lazy(
            'model:events.OfflineEvent',
            'OfflineEvent'
        ),
        related_name='offlineevent_stats',
        related_query_name='offlineevent_stat',
        on_delete=models.CASCADE,
    )
    late = models.BooleanField(_('Is late'), default=False, null=True, blank=True)
    attended = models.BooleanField(_('Has attended'), default=False, null=True, blank=True)
    score = models.IntegerField(_('Score'), default=0, null=True, blank=True)
    comment = models.TextField(_('Comment'), blank=True, null=True)
    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:events.OfflineEventsStats', 'Offline event stat')
        verbose_name_plural = pgettext_lazy('model:events.OfflineEventsStats',
                                            'Offline events stats')


class OfflineEventParticipant(models.Model):
    # ищется и связывается юзер по email в participant
    class Role(MappedChoices, mapped=ct.OfflineEvent.AccessType):
        PRIVY = 'listener', pgettext_lazy('OfflineEvent participant', 'listener')
        AUTHORIZED = 'moderator', pgettext_lazy('OfflineEvent participant', 'moderator')

    offline_event = models.ForeignKey(
        'offlineevents.OfflineEvent',
        verbose_name=pgettext_lazy(
            'model:events.OfflineEvent',
            'OfflineEvent'),
        related_name='participants',
        related_query_name='participant',
        on_delete=models.CASCADE,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    role = models.CharField(_('Role'), max_length=32, choices=Role.choices)

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy(
            'model:events.OfflineEventParticipant',
            'Offline event participant')
        verbose_name_plural = pgettext_lazy(
            'model:events.OfflineEventParticipant',
            'Offline event participants')
