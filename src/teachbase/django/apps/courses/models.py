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


class Course(models.Model):
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    description = models.TextField(_('Description'), blank=True, null=True)
    thumb_image = models.ImageField(_('Thumb image'), blank=True)
    cover_image = models.ImageField(_('Cover image'), blank=True)
    total_score = models.PositiveIntegerField(_('Total score'))
    total_tasks = models.PositiveIntegerField(_('Total tasks'))
    duration = models.PositiveIntegerField(_('Duration'), blank=True, null=True)

    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()
    tb_metadata = teachbase_metadata_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:courses.Course', 'Course')
        verbose_name_plural = pgettext_lazy('model:courses.Course', 'Courses')


class CourseSection(models.Model):
    course = models.ForeignKey(
        'courses.Course', verbose_name=pgettext_lazy('model:courses.Course', 'Course'), on_delete=models.CASCADE,
        related_name='sections', related_query_name='section',
    )
    position = models.PositiveIntegerField(_('Position'))
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    draft = models.BooleanField(_('Draft'))

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:courses.CourseSection', 'Course section')
        verbose_name_plural = pgettext_lazy('model:courses.CourseSection', 'Course sections')
        ordering = ['course', 'position']


class CourseEntity(models.Model):

    class Type(models.TextChoices):
        MATERIAL = 'material', pgettext_lazy('Course entity type', 'material')
        QUIZ = 'quiz', pgettext_lazy('Course entity type', 'quiz')
        TASK = 'task', pgettext_lazy('Course entity type', 'task')
        SCORM = 'scorm', pgettext_lazy('Course entity type', 'SCORM')
        POLL = 'poll', pgettext_lazy('Course entity type', 'poll')

    section = models.ForeignKey(
        'courses.CourseSection', verbose_name=pgettext_lazy('model:courses.CourseSection', 'Course section'),
        on_delete=models.CASCADE, related_name='entities', related_query_name='entity',
    )
    position = models.PositiveIntegerField(_('Position'))
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    type = models.CharField(_('Entity type'), max_length=32, choices=Type.choices)

    # В TB это разные модели, id могут пересекаться.
    tb_id = teachbase_id_field(unique=False)
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return f'{self.get_type_display()}: {self.name}'

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:courses.CourseEntity', 'Course entity')
        verbose_name_plural = pgettext_lazy('model:courses.CourseEntity', 'Course entities')
        constraints = [
            models.UniqueConstraint(
                'tb_id', 'type',
                name='%(app_label)s_%(class)s_tb_id_type_uniq',
            ),
        ]
        ordering = ['section', 'position']


class CourseSession(models.Model):

    class AccessType(MappedChoices, mapped=ct.CourseSession.AccessType):
        OPEN = 'open', pgettext_lazy('Access type', 'open')
        PRIVY = 'privy', pgettext_lazy('Access type', 'privy')
        AUTHORIZED = 'authorized', pgettext_lazy('Access type', 'authorized')

    class Navigation(MappedChoices, mapped=ct.CourseSession.Navigation):
        FREE = 'free', pgettext_lazy('Navigation', 'free')
        SEQUENTIAL = 'sequential', pgettext_lazy('Navigation', 'sequential')
        INTERVAL = 'interval', pgettext_lazy('Navigation', 'interval')

    class DeadlineType(MappedChoices, mapped=ct.CourseSession.DeadlineType):
        HARD = 'hard', pgettext_lazy('Deadline type', 'hard')
        SOFT = 'soft', pgettext_lazy('Deadline type', 'soft')

    course = models.ForeignKey(
        'courses.Course', verbose_name=pgettext_lazy('model:courses.Course', 'Course'), on_delete=models.CASCADE,
        related_name='sessions', related_query_name='session',
    )
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    started_at = models.DateTimeField(_('Started at'), blank=True, null=True)
    finished_at = models.DateTimeField(_('Finished at'), blank=True, null=True)
    access_type = models.CharField(_('Access type'), max_length=32, choices=AccessType.choices)
    infinitely = models.BooleanField(_('Infinitely'), null=True)
    period = models.IntegerField(_('Period'), blank=True, null=True)
    navigation = models.CharField(_('Navigation'), max_length=32, choices=Navigation.choices, blank=True, null=True)
    finished = models.BooleanField(_('Finished'))
    deadline_type = models.CharField(_('Deadline type'), max_length=32, choices=DeadlineType.choices)
    deadline_soon = models.BooleanField(_('Deadline is coming soon'))
    apply_url = models.URLField(_('Apply URL'), max_length=510)

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return self.name

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:courses.CourseSession', 'Course session')
        verbose_name_plural = pgettext_lazy('model:courses.CourseSession', 'Course sessions')
