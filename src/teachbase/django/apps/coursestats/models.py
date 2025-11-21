from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.django.apps.courses.models import CourseEntity
from teachbase.django.models import (
    created_at_field, teachbase_deleted_field, teachbase_id_field, teachbase_metadata_field, updated_at_field,
)

from . import installed


if TYPE_CHECKING:
    from teachbase.django.apps.courses.models import CourseSession
    from teachbase.django.apps.users.models import User


class UserCourseSessionStat(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    course_session = models.ForeignKey(
        'courses.CourseSession', verbose_name=pgettext_lazy('model:courses.CourseSession', 'Course session'),
        related_name='+', on_delete=models.CASCADE,
    )

    completed = models.BooleanField(_('Is completed'), db_index=True)
    success = models.BooleanField(_('Is completed successfully'), db_index=True)
    time_spent = models.PositiveIntegerField(_('Time spent'))
    score = models.PositiveIntegerField(_('User score'))
    score_percent = models.PositiveIntegerField(_('Percentage of the maximum score'))
    progress = models.PositiveIntegerField(_('User progress'))
    progress_percent = models.PositiveIntegerField(_('Percentage of the maximum progress'))
    cert_file = models.FileField(_('Certificate file'), blank=True)
    last_activity = models.DateTimeField(_('User’s last activity'), null=True, blank=True)

    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field()
    tb_deleted = teachbase_deleted_field()
    tb_metadata = teachbase_metadata_field()

    def __str__(self):
        return f'{self.user}: {self.course_session}'

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:coursestats.UserCourseSessionStat', 'User course session stat')
        verbose_name_plural = pgettext_lazy('model:coursestats.UserCourseSessionStat', 'User course session stats')


class UserCourseEntityStat(models.Model):
    Type = CourseEntity.Type

    user_course_session_stat = models.ForeignKey(
        'coursestats.UserCourseSessionStat',
        verbose_name=pgettext_lazy('model:coursestats.UserCourseSessionStat', 'User course session stat'),
        related_name='+', on_delete=models.CASCADE,
    )

    course_entity = models.ForeignKey(
        'courses.CourseEntity', verbose_name=pgettext_lazy('model:courses.CourseEntity', 'Course entity'),
        related_name='+', on_delete=models.CASCADE,
    )
    type = models.CharField(_('Entity type'), max_length=32, choices=Type.choices)

    completed = models.BooleanField(_('Is completed'), db_index=True)
    # success, score, score_percent = null для Material
    success = models.BooleanField(_('Is completed successfully'), null=True, db_index=True)
    score = models.PositiveIntegerField(_('User score'), null=True)
    score_percent = models.PositiveIntegerField(_('Percentage of the maximum score'), null=True)
    # имеет смысл для Quiz, для остальных всегда true
    effective = models.BooleanField(_('Is effective'), db_index=True, default=True)

    created_at = created_at_field()
    updated_at = updated_at_field()

    tb_id = teachbase_id_field(unique=False)
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return f'{self.user}: {self.course_session}: {self.course_entity}'

    @property
    def user(self) -> User:
        return self.user_course_session_stat.user

    @property
    def course_session(self) -> CourseSession:
        return self.user_course_session_stat.course_session

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:coursestats.UserCourseEntityStat', 'User course entity stat')
        verbose_name_plural = pgettext_lazy('model:coursestats.UserCourseEntityStat', 'User course entity stats')
        constraints = [
            models.UniqueConstraint(
                'tb_id', 'type',
                name='%(app_label)s_%(class)s_tb_id_type_uniq',
            ),
        ]
