from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.django.models import teachbase_deleted_field, teachbase_id_field, teachbase_metadata_field

from . import installed


class Webinar(models.Model):
    class State(models.TextChoices):
        WAITING = 'waiting', pgettext_lazy('Webinar state', 'waiting')
        STARTED = 'started', pgettext_lazy('Webinar state', 'started')
        FAILURE = 'failure', pgettext_lazy('Webinar state', 'failure')
        FINISHED = 'finished', pgettext_lazy('Webinar state', 'finished')
        COMPLETED = 'completed', pgettext_lazy('Webinar state', 'completed')
        OVERDUE = 'overdue', pgettext_lazy('Webinar state', 'overdue')

    class Provider(models.TextChoices):
        ZOOM = 'zoom', 'zoom'
        WEBINAR_RU = 'webinar_ru', 'webinar_ru'
        CLICKMEETING = 'clickmeeting', 'clickmeeting'
        TRUECONF = 'trueconf', 'trueconf'
        MS_TEAMS = 'ms_teams', 'ms_teams'

    class AccessType(models.TextChoices):
        OPEN = 'open', pgettext_lazy('Webinar access type', 'open')
        PRIVY = 'privy', pgettext_lazy('Webinar access type', 'privy')
        AUTHORIZED = 'authorized', pgettext_lazy('Webinar access type', 'authorized')

    class Frequency(models.TextChoices):
        ONE_TIME = 'one_time', pgettext_lazy('Webinar frequency', 'one_time')
        PERMANENT = 'permanent', pgettext_lazy('Webinar frequency', 'permanent')
        RECURRING = 'recurring', pgettext_lazy('Webinar frequency', 'recurring')

    name = models.CharField(_('Name'), max_length=1000, db_index=True)
    description = models.TextField(_('Description'), blank=True, null=True)
    icon_url = models.URLField(_('Icon url'), max_length=1024)
    bg_url = models.URLField(_('Background url'), max_length=1024)
    password = models.CharField(_('Password'), max_length=127, blank=True, null=True)
    state = models.CharField(_('State'), choices=State.choices, max_length=32)
    provider = models.CharField(_('Provider'), choices=Provider.choices, max_length=32)
    access_type = models.CharField(_('Access type'), choices=AccessType.choices, max_length=32)
    frequency = models.CharField(_('Webinar frequency'), choices=Frequency.choices, max_length=32)
    duration = models.IntegerField(_('Duration'))
    room_pin = models.IntegerField(_('Room pin'), blank=True, null=True)
    started_at = models.DateTimeField(_('Started at'), blank=True, null=True)
    finished_at = models.DateTimeField(_('Finished at'), blank=True, null=True)
    time_zone = models.CharField(_('Time Zone'), max_length=32, blank=True, null=True)
    external_id = models.CharField(_('External ID'), max_length=512, blank=True, null=True)

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()
    tb_metadata = teachbase_metadata_field()

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:webinars.Webinar', 'Webinar')
        verbose_name_plural = pgettext_lazy('model:webinars.Webinar', 'Webinars')

    def __str__(self) -> str:
        return self.name


class WebinarPersonalLink(models.Model):
    webinar = models.ForeignKey(
        'webinars.Webinar', verbose_name=pgettext_lazy('model:webinars.Webinar', 'Webinar'),
        related_name='+', on_delete=models.CASCADE,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='webinar_links', related_query_name='webinar_link', on_delete=models.CASCADE,
    )
    join_url = models.URLField(_('Join URL'), max_length=1024)

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:webinars.WebinarPersonalLink', 'Webinar personal link')
        verbose_name_plural = pgettext_lazy('model:webinars.WebinarPersonalLink', 'Webinar personal links')

    def __str__(self) -> str:
        return self.join_url


class WebinarParticipant(models.Model):
    class Role(models.TextChoices):
        LISTENER = 1, pgettext_lazy('Webinar participant', 'listener')
        PRESENTER = 2, pgettext_lazy('Webinar participant', 'presenter')

    webinar = models.ForeignKey(
        'webinars.Webinar', verbose_name=pgettext_lazy('model:webinars.Webinar', 'Webinar'),
        related_name='participants', related_query_name='participant', on_delete=models.CASCADE,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    role = models.CharField(_('Role'), max_length=32, choices=Role.choices)

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:webinars.WebinarParticipant', 'Webinar participant')
        verbose_name_plural = pgettext_lazy('model:webinars.WebinarParticipant', 'Webinar participants')

    def __str__(self) -> str:
        return f'{self.webinar} / {self.user}'


class WebinarUserStat(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'), on_delete=models.CASCADE,
        related_name='webinar_user_stats', related_query_name='webinar_user_stat',
    )
    webinar = models.ForeignKey(
        'webinars.Webinar', verbose_name=pgettext_lazy('model:webinars.Webinar', 'Webinar'),
        related_name='webinar_user_stats', related_query_name='webinar_user_stat', on_delete=models.CASCADE,
    )
    joined_at = models.DateTimeField(_('Joined at'), null=True, blank=True)
    leaved_at = models.DateTimeField(_('Leaved at'), null=True, blank=True)
    time_spent = models.PositiveIntegerField(_('Time spent'), blank=True, null=True)
    attended = models.BooleanField(_('Attended'), default=False)

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:webinars.WebinarUserStat', 'Aggregated webinar user stat')
        verbose_name_plural = pgettext_lazy('model:webinars.WebinarUserStat', 'Aggregated webinar users stats')

    def __str__(self) -> str:
        return f'{self.user}: {self.webinar}'
