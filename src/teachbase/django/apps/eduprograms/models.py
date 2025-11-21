from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.client import types as ct

from teachbase.django.models import (
    MappedChoices, created_at_field, teachbase_deleted_field, teachbase_id_field, teachbase_metadata_field,
    updated_at_field,
)

from . import installed


class EduProgram(models.Model):
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    archived = models.BooleanField(_('Archived'))
    success_score = models.PositiveIntegerField(_('Success score'))
    total_score = models.PositiveIntegerField(_('Total score'))
    icon_image = models.ImageField(_('Icon image'), blank=True)
    thumb_image = models.ImageField(_('Thumb image'), blank=True)
    bg_image = models.ImageField(_('Background image'), blank=True)

    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()
    tb_metadata = teachbase_metadata_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:eduprograms.EduProgram', 'Program')
        verbose_name_plural = pgettext_lazy('model:eduprograms.EduProgram', 'Programs')


class BaseItem(models.Model):

    class Type(MappedChoices, mapped=ct.EduProgramItem.Type):
        COURSE = 'course', pgettext_lazy('EduProgram item type', 'course')
        WEBINAR = 'webinar', pgettext_lazy('EduProgram item type', 'webinar')
        OFFLINE_EVENT = 'offline_event', pgettext_lazy('EduProgram item type', 'offline event')

    position = models.PositiveIntegerField(_('Position'))
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    type = models.CharField(_('Item type'), max_length=32, choices=Type.choices)    # noqa: VNE003

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


class EduProgramItem(BaseItem):
    program = models.ForeignKey(
        'eduprograms.EduProgram', verbose_name=pgettext_lazy('model:eduprograms.EduProgram', 'Program'),
        on_delete=models.CASCADE, related_name='items', related_query_name='item',
    )
    course = models.ForeignKey(
        'courses.Course', verbose_name=pgettext_lazy('model:courses.Course', 'Course'), related_name='+',
        blank=True, null=True, on_delete=models.CASCADE,
    )

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:eduprograms.EduProgramItem', 'Program item')
        verbose_name_plural = pgettext_lazy('model:eduprograms.EduProgramItem', 'Program items')
        ordering = ['program', 'position']

    def __str__(self):
        return self.name


class EduProgramSession(models.Model):

    class Navigation(MappedChoices, mapped=ct.EduProgramSession.Navigation):
        FREE = 'free', pgettext_lazy('EduProgramSession navigation', 'free')
        TIME_SEQUENTIAL = 'time_sequential', pgettext_lazy('EduProgramSession navigation', 'time sequential')
        RESULT_SEQUENTIAL = 'result_sequential', pgettext_lazy('EduProgramSession navigation', 'result sequential')
        PROGRESS_SEQUENTIAL = 'progress_sequential', pgettext_lazy(
            'EduProgramSession navigation', 'progress sequential')

    class State(MappedChoices, mapped=ct.EduProgramSession.State):
        PLANNED = 'planned', pgettext_lazy('EduProgramSession state', 'planned')
        CURRENT = 'current', pgettext_lazy('EduProgramSession state', 'current')
        ARCHIVED = 'archived', pgettext_lazy('EduProgramSession state', 'archived')

    class AccessType(MappedChoices, mapped=ct.EduProgramSession.AccessType):
        OPEN = 'open', pgettext_lazy('EduProgramSession access type', 'open')
        PRIVY = 'privy', pgettext_lazy('EduProgramSession access type', 'privy')
        AUTHORIZED = 'authorized', pgettext_lazy('EduProgramSession access type', 'authorized')

    program = models.ForeignKey(
        'eduprograms.EduProgram', verbose_name=pgettext_lazy('model:eduprograms.EduProgram', 'Program'),
        on_delete=models.CASCADE, related_name='sessions', related_query_name='session',
    )
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    started_at = models.DateTimeField(_('Started at'))
    finished_at = models.DateTimeField(_('Finished at'), blank=True, null=True)
    navigation = models.CharField(_('Navigation'), max_length=32, choices=Navigation.choices)
    state = models.CharField(_('State'), max_length=32, choices=State.choices)
    access_type = models.CharField(_('Access type'), max_length=32, choices=AccessType.choices)

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:eduprograms.EduProgramSession', 'Program session')
        verbose_name_plural = pgettext_lazy('model:eduprograms.EduProgramSession', 'Program sessions')


class EduProgramSessionItem(BaseItem):
    session = models.ForeignKey(
        'eduprograms.EduProgramSession',
        verbose_name=pgettext_lazy('model:eduprograms.EduProgramSession', 'Program session'),
        on_delete=models.CASCADE, related_name='items', related_query_name='item',
    )
    course_session = models.ForeignKey(
        'courses.CourseSession',
        verbose_name=pgettext_lazy('model:courses.CourseSession', 'Course session'), related_name='+',
        blank=True, null=True, on_delete=models.CASCADE,
    )
    offline_event = models.ForeignKey(
        'offlineevents.OfflineEvent',
        verbose_name=pgettext_lazy('model:events.OfflineEvent', 'OfflineEvent'),
        related_name='+', blank=True, null=True, on_delete=models.CASCADE,
    )
    webinar = models.ForeignKey(
        'webinars.Webinar', verbose_name=pgettext_lazy('model:webinars.Webinar', 'Webinar'),
        related_name='+', blank=True, null=True, on_delete=models.CASCADE,
    )

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:eduprograms.EduProgramSessionItem', 'Program session item')
        verbose_name_plural = pgettext_lazy('model:eduprograms.EduProgramSessionItem', 'Program session items')
        ordering = ['session', 'position']

    def __str__(self):
        return self.name
