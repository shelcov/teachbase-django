from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Iterator, Type

from django.db.models import Q

from teachbase.client import types as ct
from teachbase.client.exceptions import NotFound

from teachbase.django.apps.courses.controllers import CourseController, CourseEntityController, CourseSessionController
from teachbase.django.apps.users.controllers import UserController
from teachbase.django.apps.users.models import User
from teachbase.django.controllers import (
    BaseSyncController, ModelCache, ModelCacheLookupError, ModelController, PruneController, SkipSync, SyncController,
)

from .models import UserCourseEntityStat, UserCourseSessionStat


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.django.apps.courses.models import Course, CourseEntity, CourseSession
    from teachbase.django.controllers import PK, FieldValues


class UserCourseEntityStatController(SyncController[UserCourseEntityStat]):
    model = 'coursestats.UserCourseEntityStat'

    course_entity_controller_cls: ClassVar[Type[CourseEntityController]] = CourseEntityController

    def post_init(
        self, *, user_course_session_stat: UserCourseSessionStat, ct_user_course_session_stat: ct.UserCourseSessionStat,
        course_entity_cache: ModelCache[CourseEntity] | None = None,
    ) -> None:
        self.user_course_session_stat = user_course_session_stat
        self.ct_user_course_session_stat = ct_user_course_session_stat
        if course_entity_cache is None:
            course_entity_cache = self.course_entity_controller_cls(parent=self).get_cache(
                key_fields=['tb_id', 'type'], course=user_course_session_stat.course_session.course)
        self.course_entity_cache = course_entity_cache

    def get_collection(self) -> tuple[ct.UserEntityStat]:
        return self.ct_user_course_session_stat.entity_stats

    def get_field_values(self, ct_instance: ct.UserEntityStat) -> FieldValues:
        field_values = {
            'type': self.course_entity_controller_cls.get_type_by_ct_model(ct_instance.entity_type).value,
            'user_course_session_stat': self.user_course_session_stat,
            'course_entity': self.get_course_entity(ct_instance),
            'completed': ct_instance.completed,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
        }
        if ct_instance.entity_type in (ct.Quiz, ct.Task, ct.SCORM):
            field_values['success'] = ct_instance.success
            field_values['score'] = ct_instance.score
            field_values['score_percent'] = ct_instance.score_percent
        if ct_instance.entity_type is ct.Quiz:
            field_values['effective'] = ct_instance.effective
        return field_values

    def prepare_get_kwargs(self, ct_instance: ct.UserEntityStat) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['type'] = self.course_entity_controller_cls.get_type_by_ct_model(ct_instance.entity_type)
        kwargs['user_course_session_stat'] = self.user_course_session_stat
        kwargs['course_entity'] = self.get_course_entity(ct_instance)
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[UserCourseEntityStat]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(
            user_course_session_stat=self.user_course_session_stat)

    def get_course_entity(self, ct_instance: ct.UserEntityStat) -> CourseEntity:
        entity_type = self.course_entity_controller_cls.get_type_by_ct_model(ct_instance.entity_type)
        return self.course_entity_cache[ct_instance.entity_id, entity_type]


class UserCourseEntityStatPruneController(PruneController[UserCourseEntityStat]):
    model = 'coursestats.UserCourseEntityStat'

    def get_queryset_for_prune(self) -> QuerySet[UserCourseEntityStat]:
        return self.model_cls.objects.filter(
            Q(user_course_session_stat__tb_deleted=True) | Q(course_entity__tb_deleted=True))


class UserCourseSessionStatPruneController(PruneController[UserCourseSessionStat]):
    model = 'coursestats.UserCourseSessionStat'

    user_course_entity_stat_prune_controller_cls: ClassVar[Type[PruneController[UserCourseEntityStat]]] = (
        UserCourseEntityStatPruneController)

    def post_init(self, *, prune_entity_stats=True) -> None:
        self.prune_entity_stats = prune_entity_stats and self.user_course_entity_stat_prune_controller_cls.initialized

    def get_queryset_for_prune(self) -> QuerySet[UserCourseSessionStat]:
        return self.model_cls.objects.filter(Q(course_session__tb_deleted=True) | Q(user__tb_deleted=True))

    def prune(self):
        super().prune()
        if self.prune_entity_stats:
            self.user_course_entity_stat_prune_controller_cls(parent=self).prune()


class _BaseUserCourseSessionStatSyncController(SyncController[UserCourseSessionStat]):
    model = 'coursestats.UserCourseSessionStat'

    user_course_entity_stat_sync_controller_cls: ClassVar[Type[UserCourseEntityStatController]] = (
        UserCourseEntityStatController)
    course_session_controller_cls: ClassVar[Type[ModelController[CourseSession]]] = CourseSessionController

    course_entity_controller_cls: ClassVar[Type[ModelController[CourseEntity]]] = CourseEntityController

    def post_init(self, *, sync_entity_stats=True):
        self.sync_entity_stats = sync_entity_stats and self.user_course_entity_stat_sync_controller_cls.initialized
        if self.sync_entity_stats:
            self.course_entity_cache = self.course_entity_controller_cls(parent=self).get_cache(
                key_fields=['tb_id', 'type'])

    def get_field_values(self, ct_instance: ct.UserCourseSessionStat) -> FieldValues:
        return {
            'completed': ct_instance.completed,
            'success': ct_instance.success,
            'time_spent': ct_instance.time_spent,
            'score': ct_instance.score,
            'score_percent': ct_instance.score_percent,
            'progress': ct_instance.progress,
            'progress_percent': ct_instance.progress_percent,
            'cert_file': ct_instance.cert_file,
            'last_activity': ct_instance.last_activity,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
        }

    def post_sync_instance(
        self, ct_instance: ct.UserCourseSessionStat, instance: UserCourseSessionStat,
        *args, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_entity_stats and ct_instance.entity_stats is not ct.NODATA:
            self.user_course_entity_stat_sync_controller_cls(
                self.client, parent=self, user_course_session_stat=instance, ct_user_course_session_stat=ct_instance,
                course_entity_cache=self.course_entity_cache,
            ).sync(delete=delete)


class UserCourseSessionStatSyncByCourseController(_BaseUserCourseSessionStatSyncController):
    user_controller_cls: ClassVar[Type[ModelController[User]]] = UserController

    def post_init(self, *, course: Course, user_cache: ModelCache[User] | None = None, sync_entity_stats=True) -> None:
        super().post_init(sync_entity_stats=sync_entity_stats)
        self.course = course
        if user_cache is None:
            user_cache = self.user_controller_cls(parent=self).get_cache()
        self.user_cache = user_cache
        self.course_session_cache = self.course_session_controller_cls(parent=self).get_cache(course=course)

    def get_collection(self) -> Iterator[ct.UserCourseSessionStat]:
        return self.client.get_course_session_stats_iter(self.course.tb_id)

    def get_detailed_ct_instance(self, ct_instance: ct.UserCourseSessionStat) -> ct.UserCourseSessionStat:
        if self.sync_entity_stats:
            return self.client.get_course_session_stat(ct_instance)
        return ct_instance

    def pre_sync_instance(self, ct_instance: ct.Model, **kwargs) -> FieldValues | None:
        try:
            return {
                'user': self.user_cache[ct_instance.user_id],
                'course_session': self.course_session_cache[ct_instance.course_session_id],
            }
        except ModelCacheLookupError as exc:
            # Существуют записи, ссылающиеся на несуществующих пользователей (возможно и на несуществующие потоки)
            raise SkipSync(str(exc))

    def get_field_values(
        self, ct_instance: ct.UserCourseSessionStat, *, user: User, course_session: CourseSession,
    ) -> FieldValues:
        field_values = super().get_field_values(ct_instance)
        field_values['user'] = user
        field_values['course_session'] = course_session
        return field_values

    def prepare_get_kwargs(self, ct_instance: ct.UserCourseSessionStat | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['user'] = self.user_cache[ct_instance.user_id]
        kwargs['course_session'] = self.course_session_cache[ct_instance.course_session_id]
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[UserCourseSessionStat]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(course_session__course=self.course)


class UserCourseSessionStatSyncByUserController(_BaseUserCourseSessionStatSyncController):

    def post_init(
        self, *, user: User, course_session_cache: ModelCache[CourseSession] | None = None, sync_entity_stats=True,
    ) -> None:
        super().post_init(sync_entity_stats=sync_entity_stats)
        self.user = user
        if course_session_cache is None:
            course_session_cache = self.course_session_controller_cls(parent=self).get_cache()
        self.course_session_cache = course_session_cache

    def get_collection(self) -> Iterator[ct.UserCourseSessionStat]:
        for course_session in self.client.get_course_sessions_iter(participants=[self.user.tb_id]):
            try:
                yield self.client.get_course_session_stat(user=self.user.tb_id, course_session=course_session)
            except NotFound:
                # Проверяющий задания тоже входит в список participants, но не имеет статистики, поскольку не ученик.
                pass

    def pre_sync_instance(self, ct_instance: ct.UserCourseSessionStat, **kwargs) -> FieldValues | None:
        try:
            return {
                'course_session': self.course_session_cache[ct_instance.course_session_id],
            }
        except ModelCacheLookupError as exc:
            raise SkipSync(str(exc))

    def get_field_values(self, ct_instance: ct.UserCourseSessionStat, *, course_session: CourseSession) -> FieldValues:
        field_values = super().get_field_values(ct_instance)
        field_values['user'] = self.user
        field_values['course_session'] = course_session
        return field_values

    def prepare_get_kwargs(self, ct_instance: ct.UserCourseSessionStat | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['user'] = self.user
        kwargs['course_session'] = self.course_session_cache[ct_instance.course_session_id]
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[UserCourseSessionStat]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(user=self.user)


class UserCourseSessionStatSyncController(BaseSyncController[UserCourseSessionStat]):
    model = 'coursestats.UserCourseSessionStat'

    sync_by_user_controller_cls: ClassVar[Type[UserCourseSessionStatSyncByUserController]] = (
        UserCourseSessionStatSyncByUserController)
    sync_by_course_controller_cls: ClassVar[Type[UserCourseSessionStatSyncByCourseController]] = (
        UserCourseSessionStatSyncByCourseController)
    prune_controller_cls: ClassVar[Type[PruneController[UserCourseSessionStat]]] = UserCourseSessionStatPruneController

    course_controller_cls: ClassVar[Type[ModelController[Course]]] = CourseController
    user_controller_cls: ClassVar[Type[ModelController[User]]] = UserController

    def sync(self, *, user: User | None = None, course: Course | None = None, sync_entity_stats=True) -> None:
        """
        Сихронизировать статистику прохождения потоков.

        В зависимости от переданных параметров синхронизирует всю статистику аккаунта, статистику по отдельному
        пользователю или статистику по отдельному курсу.
        """
        if user is not None:
            assert course is None
            self.sync_by_user_controller_cls(self.client, parent=self, user=user).sync(
                sync_entity_stats=sync_entity_stats)
        elif course is not None:
            self.sync_by_course_controller_cls(self.client, parent=self, course=course).sync(
                sync_entity_stats=sync_entity_stats)
        else:
            self.sync_by_course(sync_entity_stats=sync_entity_stats)

    def sync_by_course(self, *, sync_entity_stats=True) -> None:
        """Синхронизировать всю статистику, итерируясь по курсам.

        Этот подход в типовом случае быстрее, чем `sync_by_user`.
        """
        user_cache = self.sync_by_course_controller_cls.user_controller_cls(parent=self).get_cache()
        for course in self.course_controller_cls(parent=self).get_queryset():
            self.sync_by_course_controller_cls(
                self.client, parent=self, course=course, user_cache=user_cache, sync_entity_stats=sync_entity_stats,
            ).sync()
        self.prune(prune_entity_stats=sync_entity_stats)

    def sync_by_user(self, *, sync_entity_stats=True) -> None:
        """Синхронизировать всю статистику, итерируясь по пользователям.

        Этот подход в типовом случае медленнее, чем `sync_by_course`.
        """
        course_session_cache = self.sync_by_user_controller_cls.course_session_controller_cls(parent=self).get_cache()
        for user in self.user_controller_cls(parent=self).get_queryset():
            self.sync_by_user_controller_cls(
                self.client, parent=self, user=user, course_session_cache=course_session_cache,
                sync_entity_stats=sync_entity_stats,
            ).sync()
        self.prune(prune_entity_stats=sync_entity_stats)

    def prune(self, *, prune_entity_stats=True) -> None:
        self.prune_controller_cls(parent=self, prune_entity_stats=prune_entity_stats).prune()
