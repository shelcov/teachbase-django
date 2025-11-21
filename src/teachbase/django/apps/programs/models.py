from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.client import types as ct

from teachbase.django.models import MappedChoices, teachbase_deleted_field, teachbase_id_field, teachbase_metadata_field

from . import installed


class Program(models.Model):

    class Navigation(MappedChoices, mapped=ct.Program.Navigation):
        FREE = 'free', pgettext_lazy('Navigation', 'free')
        SEQUENTIAL = 'sequential', pgettext_lazy('Navigation', 'sequential')
        INTERVAL = 'interval', pgettext_lazy('Navigation', 'interval')

    class ProgramNavigation(MappedChoices, mapped=ct.Program.ProgramNavigation):
        FREE = 'free', pgettext_lazy('Navigation', 'free')
        SEQUENTIAL = 'sequential', pgettext_lazy('Navigation', 'sequential')

    name = models.CharField(_('Name'), max_length=255, db_index=True)
    description = models.TextField(_('Description'), blank=True, null=True)
    started_at = models.DateTimeField(_('Started at'), blank=True, null=True)
    finished_at = models.DateTimeField(_('Finished at'), blank=True, null=True)
    infinitely = models.BooleanField(_('Infinitely'))
    navigation = models.CharField(_('Navigation'), max_length=32, choices=Navigation.choices)
    program_navigation = models.CharField(_('Program navigation'), max_length=32, choices=ProgramNavigation.choices)
    finished = models.BooleanField(_('Finished'))
    cover_image = models.ImageField(_('Cover image'), blank=True)
    thumb_image = models.ImageField(_('Thumb image'), blank=True)
    bg_image = models.ImageField(_('Background image'), blank=True)

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()
    tb_metadata = teachbase_metadata_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:programs.Program', 'Program')
        verbose_name_plural = pgettext_lazy('model:programs.Program', 'Programs')


class ProgramSession(models.Model):
    course_session = models.OneToOneField(
        'courses.CourseSession', verbose_name=pgettext_lazy('model:courses.CourseSession', 'Course session'),
        related_name='program_session', primary_key=True, on_delete=models.CASCADE,
    )
    program = models.ForeignKey(
        'programs.Program', verbose_name=pgettext_lazy('model:programs.Program', 'Program'), on_delete=models.CASCADE,
        related_name='sessions', related_query_name='session',
    )
    position = models.PositiveIntegerField(_('Position'))

    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.course_session.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:programs.ProgramSession', 'Program session')
        verbose_name_plural = pgettext_lazy('model:programs.ProgramSession', 'Program sessions')
