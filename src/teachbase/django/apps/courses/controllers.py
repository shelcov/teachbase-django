from __future__ import annotations

import inspect
from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Iterator, Type

from teachbase.client import types as ct

from teachbase.django.controllers import ModelController, PruneController, SyncController, _M

from .models import Course, CourseEntity, CourseSection, CourseSession


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.django.controllers import PK, FieldValues


class CourseController(ModelController[Course]):
    model = 'courses.Course'


class CourseSessionController(ModelController[CourseSession]):
    model = 'courses.CourseSession'


class CourseEntityController(ModelController[CourseEntity]):
    model = 'courses.CourseEntity'

    CT_MODEL_TO_TYPE_ENUM_MAP = {
        ct.Material: CourseEntity.Type.MATERIAL,
        ct.Quiz: CourseEntity.Type.QUIZ,
        ct.Task: CourseEntity.Type.TASK,
        ct.SCORM: CourseEntity.Type.SCORM,
        ct.Poll: CourseEntity.Type.POLL,
    }

    @classmethod
    def get_type_by_ct_model(cls, ct_model: Type[ct.CourseEntity] | ct.CourseEntity) -> CourseEntity.Type:
        if not inspect.isclass(ct_model):
            ct_model = type(ct_model)
        assert issubclass(ct_model, ct.CourseEntity)
        return cls.CT_MODEL_TO_TYPE_ENUM_MAP[ct_model]


class CourseSessionSyncController(SyncController[CourseSession]):
    model = 'courses.CourseSession'

    def post_init(self, *, course: Course):
        self.course = course

    def get_collection(self) -> Iterator[ct.CourseSession]:
        return self.client.get_course_sessions_iter(self.course.tb_id)

    def get_field_values(self, ct_instance: ct.CourseSession) -> FieldValues:
        return {
            'name': ct_instance.name,
            'started_at': ct_instance.started_at,
            'finished_at': ct_instance.finished_at,
            'access_type': ct_instance.access_type,
            'infinitely': ct_instance.infinitely,
            'period': ct_instance.period,
            'navigation': ct_instance.navigation,
            'finished': ct_instance.finished,
            'deadline_type': ct_instance.deadline_type,
            'deadline_soon': ct_instance.deadline_soon,
            'apply_url': ct_instance.apply_url,
        }

    def prepare_get_kwargs(self, ct_instance: ct.CourseSession | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['course'] = self.course
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[CourseSession]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(course=self.course)


class CourseSessionPruneController(PruneController[CourseSession]):
    model = 'courses.CourseSession'

    def get_queryset_for_prune(self) -> QuerySet[CourseSession]:
        return self.model_cls.objects.filter(course__tb_deleted=True)


class CourseEntitySyncController(SyncController[CourseEntity]):
    model = 'courses.CourseEntity'

    course_entity_controller_cls: ClassVar[Type[CourseEntityController]] = CourseEntityController

    def post_init(self, *, section: CourseSection, ct_section: ct.CourseSection) -> None:
        self.section = section
        self.ct_section = ct_section

    def get_collection(self) -> tuple[ct.CourseEntity]:
        return self.ct_section.entities

    def get_instance(self, ct_instance: ct.Model | ct.Id) -> _M:
        fields = self.prepare_get_kwargs(ct_instance)
        fields.pop("section")
        _instance =  self.model_cls.objects.get(**fields)
        if _instance.section != self.section:
            _instance.section=self.section
            _instance.save(update_fields=["section"])

    def get_field_values(self, ct_instance: ct.CourseEntity) -> FieldValues:
        return {
            'position': ct_instance.section_position,
            'name': ct_instance.name,
            'type': self.course_entity_controller_cls.get_type_by_ct_model(ct_instance).value,
        }

    def prepare_get_kwargs(self, ct_instance: ct.CourseEntity | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['type'] = self.course_entity_controller_cls.get_type_by_ct_model(ct_instance)
        kwargs['section'] = self.section
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[CourseEntity]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(section=self.section)


class CourseEntityPruneController(PruneController[CourseEntity]):
    model = 'courses.CourseEntity'

    def get_queryset_for_prune(self) -> QuerySet[CourseEntity]:
        return self.model_cls.objects.filter(section__tb_deleted=True)


class CourseSectionSyncController(SyncController[CourseSection]):
    model = 'courses.CourseSection'

    entity_sync_controller_cls = CourseEntitySyncController

    def post_init(self, *, course: Course, ct_course: ct.Course, sync_entities: bool = True) -> None:
        self.course = course
        self.ct_course = ct_course
        self.sync_entities = sync_entities

    def get_collection(self) -> tuple[ct.CourseSection]:
        return self.ct_course.sections

    def get_field_values(self, ct_instance: ct.CourseSection) -> FieldValues:
        return {
            'position': ct_instance.position,
            'name': ct_instance.name,
            'draft': bool(ct_instance.draft),
        }

    def prepare_get_kwargs(self, ct_instance: ct.CourseSection | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['course'] = self.course
        return kwargs

    def post_sync_instance(
        self, ct_instance: ct.CourseSection, instance: CourseSection, created: bool, *, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_entities:
            self.entity_sync_controller_cls(
                self.client, parent=self, section=instance, ct_section=ct_instance).sync(delete=delete)

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[CourseSection]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(course=self.course)


class CourseSectionPruneController(PruneController[CourseSection]):
    model = 'courses.CourseSection'

    entity_prune_controller_cls = CourseEntityPruneController

    def post_init(self, *, prune_entities: bool = True) -> None:
        self.prune_entities = prune_entities

    def get_queryset_for_prune(self) -> QuerySet[CourseSection]:
        return self.model_cls.objects.filter(course__tb_deleted=True)

    def prune(self) -> None:
        super().prune()
        if self.prune_entities:
            self.entity_prune_controller_cls(parent=self).prune()


class CourseSyncController(SyncController[Course]):
    model = 'courses.Course'

    section_sync_controller_cls = CourseSectionSyncController
    session_sync_controller_cls = CourseSessionSyncController
    section_prune_controller_cls = CourseSectionPruneController
    session_prune_controller_cls = CourseSessionPruneController

    def post_init(self, *, sync_sections: bool = True, sync_entities: bool | None = None, sync_sessions: bool = True):
        if not sync_sections and sync_entities:
            self.log.warning('ignoring sync_entities=True since sync_sections=False')
            sync_entities = False
        if sync_entities is None:
            sync_entities = sync_sections
        self.sync_sections = sync_sections
        self.sync_entities = sync_entities
        self.sync_sessions = sync_sessions

    def get_collection(self) -> Iterator[ct.Course]:
        return self.client.get_courses_iter()

    def get_detailed_ct_instance(self, ct_instance: ct.Course) -> ct.Course:
        if self.sync_sections:
            return self.client.get_course(ct_instance.id)
        return ct_instance

    def get_field_values(self, ct_instance: ct.Course) -> FieldValues:
        return {
            'name': ct_instance.name,
            'description': ct_instance.description,
            'total_score': ct_instance.total_score,
            'total_tasks': ct_instance.total_tasks,
            'duration': ct_instance.duration,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
            'cover_image': ct_instance.cover_url,
            'thumb_image': ct_instance.thumb_url,
        }

    def post_sync_instance(
        self, ct_instance: ct.Course, instance: Course, created: bool, *, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_sections and ct_instance.sections is not ct.NODATA:
            self.section_sync_controller_cls(
                self.client, parent=self,
                sync_entities=self.sync_entities, course=instance, ct_course=ct_instance,
            ).sync(delete=delete)
        if self.sync_sessions:
            self.session_sync_controller_cls(self.client, parent=self, course=instance).sync(delete=delete)

    def post_sync_collection(self, *args, delete: bool = True, **kwargs) -> None:
        if not delete:
            return
        if self.sync_sections:
            self.section_prune_controller_cls(parent=self, prune_entities=self.sync_entities).prune()
        if self.sync_sessions:
            self.session_prune_controller_cls(parent=self).prune()
