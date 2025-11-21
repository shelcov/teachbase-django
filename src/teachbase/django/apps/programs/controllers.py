from __future__ import annotations

from typing import TYPE_CHECKING, Any, Iterable, Iterator

from teachbase.django.apps.courses.controllers import CourseSessionSyncController, CourseSyncController
from teachbase.django.apps.courses.models import CourseSession
from teachbase.django.controllers import PruneController, SyncController

from .models import Program, ProgramSession


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.client import types as ct

    from teachbase.django.controllers import PK, FieldValues


class ProgramSessionSyncController(SyncController[ProgramSession]):
    model = 'programs.ProgramSession'

    course_sync_controller_cls = CourseSyncController
    session_sync_controller_cls = CourseSessionSyncController

    def post_init(
        self, program: Program, ct_program: ct.Program, *, sync_courses: bool = True, sync_course_sessions: bool = True,
    ) -> None:
        self.program = program
        self.ct_program = ct_program
        self.sync_courses = sync_courses
        self.sync_course_sessions = sync_course_sessions
        self.course_sync_controller = self.course_sync_controller_cls(
            self.client, parent=self, sync_sections=False, sync_sessions=False)

    def get_collection(self) -> tuple[ProgramSession]:
        return self.ct_program.sessions

    def pre_sync_instance(self, ct_instance: ct.ProgramSession, **kwargs) -> FieldValues:
        if self.sync_courses:
            course = self.course_sync_controller.sync_instance(ct_instance.course)
        else:
            course = self.course_sync_controller.get_instance(ct_instance.course)
        session_sync_controller = self.session_sync_controller_cls(self.client, parent=self, course=course)
        if self.sync_course_sessions:
            course_session = session_sync_controller.sync_instance(ct_instance)
        else:
            course_session = session_sync_controller.get_instance(ct_instance)
        return {'course_session': course_session}

    def get_field_values(self, ct_instance: ct.ProgramSession, *, course_session: CourseSession) -> FieldValues:
        return {
            'course_session': course_session,
            'position': ct_instance.position,
        }

    def prepare_get_kwargs(self, ct_instance: ct.ProgramSession | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['course_session__tb_id'] = kwargs.pop('tb_id')
        kwargs['program'] = self.program
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[ProgramSession]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(program=self.program)


class CourseSessionPruneController(PruneController[CourseSession]):
    model = 'courses.CourseSession'

    def get_queryset_for_prune(self) -> QuerySet[ProgramSession]:
        return self.model_cls.objects.filter(program_session__tb_deleted=True)


class ProgramSessionPruneController(PruneController[ProgramSession]):
    model = 'programs.ProgramSession'

    course_session_prune_controller_cls = CourseSessionPruneController

    def prune(self):
        super().prune()
        if self.course_session_prune_controller_cls.initialized:
            self.course_session_prune_controller_cls(parent=self).prune()

    def get_queryset_for_prune(self) -> QuerySet[ProgramSession]:
        return self.model_cls.objects.filter(program__tb_deleted=True)


class ProgramSyncController(SyncController[Program]):
    model = 'programs.Program'

    session_sync_controller_cls = ProgramSessionSyncController
    session_prune_controller_cls = ProgramSessionPruneController

    def post_init(
        self, *, sync_courses: bool = True, sync_program_sessions: bool = True,
        sync_course_sessions: bool | None = None,
    ):
        # NB: курсы синхронизируются без разделов
        self.sync_courses = sync_courses
        self.sync_program_sessions = sync_program_sessions
        if sync_course_sessions is None:
            sync_course_sessions = sync_program_sessions
        self.sync_course_sessions = sync_course_sessions

    def get_collection(self) -> Iterator[ct.Program]:
        if self.sync_program_sessions:
            return self._get_detailed_collection()
        return self.client.get_programs_iter()

    def _get_detailed_collection(self) -> Iterator[ct.Program]:
        for ct_program in self.client.get_programs_iter():
            yield self.client.get_program(ct_program.id)

    def get_field_values(self, ct_instance: ct.Program) -> FieldValues:
        return {
            'name': ct_instance.name,
            'description': ct_instance.description,
            'started_at': ct_instance.started_at,
            'finished_at': ct_instance.finished_at,
            'infinitely': ct_instance.infinitely,
            'navigation': ct_instance.navigation,
            'program_navigation': ct_instance.program_navigation,
            'finished': ct_instance.finished,
            'cover_image': ct_instance.cover_url,
            'thumb_image': ct_instance.thumb_url,
            'bg_image': ct_instance.bg_url,
        }

    def post_sync_instance(
        self, ct_instance: ct.Program, instance: Program, created: bool, *, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_program_sessions:
            self.session_sync_controller_cls(
                self.client, parent=self,
                program=instance, ct_program=ct_instance,
                sync_courses=self.sync_courses, sync_course_sessions=self.sync_course_sessions,
            ).sync(delete=delete)

    def post_sync_collection(self, *args, delete: bool = True, **kwargs) -> None:
        if delete and self.sync_program_sessions:
            self.session_prune_controller_cls(parent=self).prune()
