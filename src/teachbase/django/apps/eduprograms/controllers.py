from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Iterator, Type

from django.db import models

from teachbase.client import types as ct

from teachbase.django.apps.courses.controllers import CourseSessionSyncController, CourseSyncController
from teachbase.django.apps.offlineevents.controllers import OfflineEventSyncController
from teachbase.django.apps.offlineevents.models import OfflineEvent
from teachbase.django.apps.webinars.controllers import WebinarSyncController
from teachbase.django.apps.webinars.models import Webinar
from teachbase.django.controllers import PruneController, SyncController

from .models import EduProgram, EduProgramItem, EduProgramSession, EduProgramSessionItem


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.django.apps.courses.models import Course, CourseSession
    from teachbase.django.controllers import PK, FieldValues


class EduProgramSessionItemSyncController(SyncController[EduProgramSessionItem]):
    model = 'eduprograms.EduProgramSessionItem'

    course_sync_controller_cls: ClassVar[Type[SyncController]] = CourseSyncController
    course_session_sync_controller_cls: ClassVar[Type[SyncController]] = CourseSessionSyncController

    webinar_sync_controller_cls: ClassVar[Type[SyncController]] = WebinarSyncController
    offline_events_sync_controller_cls: ClassVar[Type[SyncController]] = OfflineEventSyncController

    webinar_sync_controller: SyncController
    offline_events_sync_controller: SyncController

    _has_course_session_fk: ClassVar[bool] = False
    _has_webinar_fk: ClassVar[bool] = False
    _has_offline_event_fk: ClassVar[bool] = False

    course_sync_controller: SyncController | None = None

    @classmethod
    def inspect_model_field(cls, field_name: str, field: models.Field | models.ForeignObjectRel) -> None:
        super().inspect_model_field(field_name, field)
        if not isinstance(field, models.ForeignKey):
            return
        if field_name == 'course_session':
            cls._has_course_session_fk = True
        elif field_name == 'webinar':
            cls._has_webinar_fk = True
        elif field_name == 'offline_event':
            cls._has_offline_event_fk = True

    def post_init(
        self, *,
        session: EduProgramSession,
        sync_course_sessions: bool = True, sync_courses: bool | None = None,
        sync_webinars: bool | None = None, sync_offline_events: bool | None = None,
    ) -> None:
        self.session = session
        if sync_courses is None:
            sync_courses = sync_course_sessions
        elif sync_courses:
            assert sync_course_sessions
        self.sync_courses = sync_courses
        self.sync_course_sessions = sync_course_sessions
        if self._has_course_session_fk:
            self.course_sync_controller = self.course_sync_controller_cls(
                self.client, parent=self, sync_sections=False, sync_sessions=False)

        self.sync_webinars = sync_webinars
        if self._has_webinar_fk:
            self.webinar_sync_controller = self.webinar_sync_controller_cls(self.client, parent=self)

        self.sync_offline_events = sync_offline_events
        if self._has_offline_event_fk:
            self.offline_events_sync_controller = self.offline_events_sync_controller_cls(self.client, parent=self)

    def get_collection(self) -> Iterator[ct.EduProgramSessionItem]:
        program_id = self.session.program.tb_id
        session_id = self.session.tb_id
        for ct_item in self.client.get_edu_program_session_items_iter(program_id, session_id):
            yield self.client.get_edu_program_session_item(program_id, session_id, ct_item.id)

    def _pre_sync_course_instance(self, ct_instance: ct.EduProgramSessionItem, **kwargs) -> FieldValues | None:
        if self.course_sync_controller is None:
            return None
        if self.sync_courses:
            course = self.course_sync_controller.sync_instance(ct_instance.content)
        else:
            course = self.course_sync_controller.get_instance(ct_instance.content)
        course_session_sync_controller = self.course_session_sync_controller_cls(
            self.client, parent=self.course_sync_controller, course=course)
        if self.sync_course_sessions:
            course_session = course_session_sync_controller.sync_instance(ct_instance.course_session)
        else:
            course_session = course_session_sync_controller.get_instance(ct_instance.course_session)
        return {'course_session': course_session}

    def _pre_sync_webinar_instance(self, ct_instance: ct.EduProgramSessionItem, **kwargs) -> FieldValues | None:
        if not self._has_webinar_fk:
            return
        if self.sync_webinars:
            webinar = self.webinar_sync_controller.sync_instance(ct_instance.content)
        else:
            webinar = self.webinar_sync_controller.get_instance(ct_instance.content)
        return {'webinar': webinar}

    def _pre_sync_offline_event_instance(self, ct_instance: ct.EduProgramSessionItem, **kwargs) -> FieldValues | None:
        if not self._has_offline_event_fk:
            return
        if self.sync_offline_events:
            offline_event = self.offline_events_sync_controller.sync_instance(ct_instance.content)
        else:
            offline_event = self.offline_events_sync_controller.get_instance(ct_instance.content)
        return {'offline_event': offline_event}

    def pre_sync_instance(self, ct_instance: ct.EduProgramSessionItem, **kwargs) -> FieldValues | None:
        if ct_instance.type is ct.EduProgramItem.Type.COURSE:
            return self._pre_sync_course_instance(ct_instance, **kwargs)
        elif ct_instance.type is ct.EduProgramItem.Type.WEBINAR:
            return self._pre_sync_webinar_instance(ct_instance, **kwargs)
        elif ct_instance.type is ct.EduProgramItem.Type.OFFLINE_EVENT:
            return self._pre_sync_offline_event_instance(ct_instance, **kwargs)

    def get_field_values(
        self, ct_instance: ct.EduProgramSessionItem, *,
        course_session: CourseSession | None = None,
        webinar: Webinar | None = None,
        offline_event: OfflineEvent | None = None,
    ) -> FieldValues:
        field_values = {
            'position': ct_instance.position,
            'name': ct_instance.name,
            'type': ct_instance.type,
        }
        if course_session:
            field_values['course_session'] = course_session
        elif webinar:
            field_values['webinar'] = webinar
        elif offline_event:
            field_values['offline_event'] = offline_event
        return field_values

    def prepare_get_kwargs(self, ct_instance: ct.EduProgramSessionItem | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['session'] = self.session
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[EduProgramSessionItem]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(session=self.session)


class EduProgramSessionItemPruneController(PruneController[EduProgramSessionItem]):
    model = 'eduprograms.EduProgramSessionItem'

    def get_queryset_for_prune(self) -> QuerySet[EduProgramSessionItem]:
        return self.model_cls.objects.filter(session__tb_deleted=True)


class EduProgramSessionSyncController(SyncController[EduProgramSession]):
    model = 'eduprograms.EduProgramSession'

    item_sync_controller_cls: ClassVar[Type[SyncController]] = EduProgramSessionItemSyncController

    def post_init(
        self, *, program: EduProgram, sync_items: bool = True,
        sync_course_sessions: bool | None = None, sync_courses: bool | None = None,
    ) -> None:
        self.program = program
        self.sync_items = sync_items
        if sync_course_sessions is None:
            sync_course_sessions = sync_items
        elif sync_course_sessions:
            assert sync_items
        self.sync_course_sessions = sync_course_sessions
        self.sync_courses = sync_courses

    def get_collection(self) -> Iterator[ct.EduProgramSession]:
        return self.client.get_edu_program_sessions_iter(self.program.tb_id)

    def get_field_values(self, ct_instance: ct.EduProgramSession) -> FieldValues:
        return {
            'name': ct_instance.name,
            'started_at': ct_instance.started_at,
            'finished_at': ct_instance.finished_at,
            'navigation': ct_instance.navigation,
            'state': ct_instance.state,
            'access_type': ct_instance.access_type,
        }

    def prepare_get_kwargs(self, ct_instance: ct.EduProgramSession | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['program'] = self.program
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[EduProgramSession]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(program=self.program)

    def post_sync_instance(
        self, ct_instance: ct.EduProgramSession, instance: EduProgramSession, created: bool, *,
        delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_items:
            self.item_sync_controller_cls(
                self.client, parent=self, session=instance,
                sync_course_sessions=self.sync_course_sessions, sync_courses=self.sync_courses,
            ).sync(delete=delete)


class EduProgramSessionPruneController(PruneController[EduProgramSession]):
    model = 'eduprograms.EduProgramSession'

    item_prune_controller_cls: ClassVar[Type[PruneController]] = EduProgramSessionItemPruneController

    def post_init(self, *, prune_items: bool = True) -> None:
        self.prune_items = prune_items

    def get_queryset_for_prune(self) -> QuerySet[EduProgramSession]:
        return self.model_cls.objects.filter(program__tb_deleted=True)

    def prune(self):
        super().prune()
        if self.prune_items:
            self.item_prune_controller_cls(parent=self).prune()


class EduProgramItemSyncController(SyncController[EduProgramItem]):
    model = 'eduprograms.EduProgramItem'

    course_sync_controller_cls: ClassVar[Type[SyncController]] = CourseSyncController

    _has_course_fk: ClassVar[bool] = False
    _has_webinar_fk: ClassVar[bool] = False
    _has_offline_event_fk: ClassVar[bool] = False

    course_sync_controller: SyncController | None = None

    @classmethod
    def inspect_model_field(cls, field_name: str, field: models.Field | models.ForeignObjectRel) -> None:
        super().inspect_model_field(field_name, field)
        if not isinstance(field, models.ForeignKey):
            return
        if field_name == 'course':
            cls._has_course_fk = True
        elif field_name == 'webinar':
            cls._has_webinar_fk = True
        elif field_name == 'offline_event':
            cls._has_offline_event_fk = True

    def post_init(self, *, program: EduProgram, sync_courses: bool = True) -> None:
        self.program = program
        self.sync_courses = sync_courses
        if self._has_course_fk:
            self.course_sync_controller = self.course_sync_controller_cls(
                self.client, parent=self, sync_sections=False, sync_sessions=False)

    def get_collection(self) -> Iterator[ct.EduProgramItem]:
        program_id = self.program.tb_id
        for ct_item in self.client.get_edu_program_items_iter(program_id):
            yield self.client.get_edu_program_item(program_id, ct_item.id)

    def pre_sync_instance(self, ct_instance: ct.EduProgramItem, **kwargs) -> FieldValues | None:
        if ct_instance.type is not ct.EduProgramItem.Type.COURSE:
            return None
        if self.course_sync_controller is None:
            return None
        if self.sync_courses:
            course = self.course_sync_controller.sync_instance(ct_instance.content)
        else:
            course = self.course_sync_controller.get_instance(ct_instance.content)
        return {'course': course}

    def get_field_values(self, ct_instance: ct.EduProgramItem, *, course: Course | None = None) -> FieldValues:
        field_values = {
            'position': ct_instance.position,
            'name': ct_instance.name,
            'type': ct_instance.type,
        }
        if course is not None:
            field_values['course'] = course
        return field_values

    def prepare_get_kwargs(self, ct_instance: ct.EduProgramItem | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['program'] = self.program
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[EduProgramItem]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(program=self.program)


class EduProgramItemPruneController(PruneController[EduProgramItem]):
    model = 'eduprograms.EduProgramItem'

    def get_queryset_for_prune(self) -> QuerySet[EduProgramItem]:
        return self.model_cls.objects.filter(program__tb_deleted=True)


class EduProgramSyncController(SyncController[EduProgram]):
    model = 'eduprograms.EduProgram'

    item_sync_controller_cls: ClassVar[Type[SyncController]] = EduProgramItemSyncController
    item_prune_controller_cls: ClassVar[Type[PruneController]] = EduProgramItemPruneController
    session_sync_controller_cls: ClassVar[Type[SyncController]] = EduProgramSessionSyncController
    session_prune_controller_cls: ClassVar[Type[PruneController]] = EduProgramSessionPruneController

    _use_detailed: ClassVar[bool]

    @classmethod
    def post_class_initialized(cls):
        super().post_class_initialized()
        if cls.exclude_fields and set(cls.exclude_fields) >= {'total_score', 'icon_image', 'thumb_image', 'bg_image'}:
            cls._use_detailed = False
        else:
            cls._use_detailed = True

    def post_init(
        self, *, sync_items: bool = True, sync_sessions: bool = True,
        sync_course_sessions: bool | None = None, sync_courses: bool | None = None,
    ) -> None:
        if sync_course_sessions is None:
            sync_course_sessions = sync_sessions and sync_items
        elif sync_course_sessions:
            assert sync_sessions and sync_items
        sync_course_sessions
        if sync_courses is None:
            sync_courses = sync_items
        elif sync_courses:
            assert sync_items
        self.sync_items = sync_items
        self.sync_sessions = sync_sessions
        self.sync_courses = sync_courses
        self.sync_course_sessions = sync_course_sessions

    def get_collection(self) -> Iterator[ct.EduProgram]:
        return self.client.get_edu_programs_iter()

    def get_detailed_ct_instance(self, ct_instance: ct.EduProgram) -> ct.EduProgram:
        if self._use_detailed:
            return self.client.get_edu_program(ct_instance.id)
        return ct_instance

    def get_field_values(self, ct_instance: ct.EduProgram) -> FieldValues:
        return {
            'name': ct_instance.name,
            'archived': ct_instance.archived,
            'success_score': ct_instance.success_score,
            'total_score': ct_instance.total_score,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
            'icon_image': ct_instance.icon_url,
            'thumb_image': ct_instance.thumb_url,
            'bg_image': ct_instance.bg_url,
        }

    def post_sync_instance(
        self, ct_instance: ct.EduProgram, instance: EduProgram, created: bool, *, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_items:
            self.item_sync_controller_cls(
                self.client, parent=self, program=instance, sync_courses=self.sync_courses).sync(delete=delete)
        if self.sync_sessions:
            self.session_sync_controller_cls(
                self.client, parent=self, program=instance, sync_items=self.sync_items,
                sync_course_sessions=self.sync_course_sessions, sync_courses=self.sync_courses,
            ).sync(delete=delete)

    def post_sync_collection(self, *args, delete: bool = True, **kwargs) -> None:
        if not delete:
            return
        if self.sync_items:
            self.item_prune_controller_cls(parent=self).prune()
        if self.sync_sessions:
            self.session_prune_controller_cls(parent=self, prune_items=self.sync_items).prune()
