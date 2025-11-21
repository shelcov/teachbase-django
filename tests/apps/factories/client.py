import factory

from teachbase.client import types as ct

from .common import (
    bool_factory, count_factory, datetime_factory, duration_factory, email_factory, enum_factory, first_name_factory,
    last_name_factory, name_factory, nullable, phone_factory, position_factory, role_id_factory, score_factory,
    tb_id_factory, text_factory, url_factory,
)


class UserFactory(factory.Factory):
    id = tb_id_factory
    email = nullable(email_factory)
    phone = factory.Maybe('email', nullable(phone_factory), phone_factory)
    first_name = nullable(first_name_factory)
    last_name = nullable(last_name_factory)
    is_active = bool_factory
    is_locked = bool_factory
    created_at = datetime_factory
    updated_at = datetime_factory
    external_id = nullable(factory.Faker('hexify', text='^' * 16))
    role_id = role_id_factory

    class Params:
        detailed = factory.Trait(
            has_password=bool_factory,
        )

    class Meta:
        model = ct.User


class LabelFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    group_id = tb_id_factory
    created_at = nullable(datetime_factory)
    updated_at = nullable(datetime_factory)

    class Meta:
        model = ct.Label


class LabelGroupFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    labels = factory.LazyAttribute(lambda self: [LabelFactory(group_id=self.id) for _ in range(self.number_of_labels)])
    created_at = nullable(datetime_factory)
    updated_at = nullable(datetime_factory)

    class Meta:
        model = ct.LabelGroup

    class Params:
        number_of_labels = 3


class CustomFieldFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    type = enum_factory(ct.CustomField.Type)
    position = position_factory
    visible = bool_factory
    editable = bool_factory

    class Meta:
        model = ct.CustomField


class CourseFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    description = nullable(text_factory)
    thumb_url = nullable(url_factory)
    cover_url = nullable(url_factory)
    total_score = score_factory
    total_tasks = factory.Faker('random_int', min=0, max=10)
    duration = nullable(duration_factory)
    created_at = datetime_factory
    updated_at = datetime_factory

    class Params:
        number_of_sections = 1
        detailed = factory.Trait(
            sections=factory.LazyAttribute(lambda self: tuple(
                CourseSectionFactory(course_id=self.id, position=idx + 1) for idx in range(self.number_of_sections))))

    class Meta:
        model = ct.Course


class CourseSectionFactory(factory.Factory):
    id = tb_id_factory
    course_id = tb_id_factory
    position = position_factory
    name = name_factory
    draft = bool_factory
    entities = ()

    class Meta:
        model = ct.CourseSection


class _CourseEntityFactory(factory.Factory):
    id = tb_id_factory
    course_id = tb_id_factory
    section_id = tb_id_factory
    section_position = position_factory
    name = name_factory


class MaterialFactory(_CourseEntityFactory):
    description = nullable(text_factory)
    is_external = bool_factory
    created_at = datetime_factory
    updated_at = datetime_factory

    class Meta:
        model = ct.Material


class QuizFactory(_CourseEntityFactory):
    attempts = nullable(factory.Faker('random_int', min=1, max=5))
    grading_method = enum_factory(ct.Quiz.GradingMethod)
    time_limit = nullable(factory.Faker('random_int', min=0, max=3600, step=30))
    weight = factory.Faker('random_int', min=0, max=100)
    total_score = score_factory
    questions_count = factory.Faker('random_int', min=1, max=10)
    required = bool_factory
    created_at = datetime_factory
    updated_at = datetime_factory

    class Meta:
        model = ct.Quiz


class TaskFactory(_CourseEntityFactory):
    description = text_factory
    score = score_factory
    required = bool_factory
    created_at = datetime_factory
    updated_at = datetime_factory

    class Meta:
        model = ct.Task


class SCORMFactory(_CourseEntityFactory):
    description = text_factory
    resource_url = nullable(url_factory)
    score = score_factory

    class Meta:
        model = ct.SCORM


class PollFactory(_CourseEntityFactory):
    required = bool_factory
    introduction = nullable(text_factory)
    final_message = nullable(text_factory)

    class Meta:
        model = ct.Poll


class CourseSessionFactory(factory.Factory):
    id = tb_id_factory
    course_id = tb_id_factory
    name = name_factory
    started_at = nullable(datetime_factory)
    finished_at = nullable(datetime_factory)
    infinitely = bool_factory
    access_type = enum_factory(ct.CourseSession.AccessType)
    finished = bool_factory
    navigation = nullable(enum_factory(ct.CourseSession.Navigation))
    apply_url = url_factory
    deadline_soon = bool_factory
    deadline_type = enum_factory(ct.CourseSession.DeadlineType)
    period = nullable(factory.Faker('random_int', min=0, max=100, step=5))

    class Meta:
        model = ct.CourseSession


class ProgramSessionFactory(CourseSessionFactory):
    course = factory.SubFactory(CourseFactory)
    position = position_factory

    class Meta:
        model = ct.ProgramSession


class ProgramFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    description = nullable(text_factory)
    started_at = nullable(datetime_factory)
    finished_at = nullable(datetime_factory)
    infinitely = bool_factory
    navigation = enum_factory(ct.Program.Navigation)
    program_navigation = enum_factory(ct.Program.ProgramNavigation)
    finished = bool_factory
    thumb_url = nullable(url_factory)
    cover_url = nullable(url_factory)
    bg_url = nullable(url_factory)

    class Params:
        number_of_sessions = 3
        detailed = factory.Trait(
            sessions=factory.LazyAttribute(
                lambda self: tuple(ProgramSessionFactory(position=p) for p in range(1, self.number_of_sessions + 1))))

    class Meta:
        model = ct.Program


class EduProgramFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    archived = bool_factory
    success_score = score_factory
    assignments_count = count_factory
    sessions_count = count_factory
    courses_count = count_factory
    meetings_count = count_factory
    events_count = count_factory
    created_at = datetime_factory
    updated_at = datetime_factory

    class Params:
        detailed = factory.Trait(
            total_score=score_factory,
            bg_url=nullable(url_factory),
            icon_url=nullable(url_factory),
            thumb_url=nullable(url_factory),
        )

    class Meta:
        model = ct.EduProgram


class _BaseEduProgramItemFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    type = enum_factory(ct.EduProgramItem.Type)
    content_id = tb_id_factory
    position = position_factory


class EduProgramItemFactory(_BaseEduProgramItemFactory):

    class Params:
        # TODO: добавить недостающие фабрики типов контента
        detailed = factory.Trait(
            content=factory.LazyAttribute(
                lambda self: CourseFactory(id=self.content_id) if self.type is ct.EduProgramItem.Type.COURSE else None))

    class Meta:
        model = ct.EduProgramItem


class EduProgramSessionFactory(factory.Factory):
    id = tb_id_factory
    name = name_factory
    started_at = datetime_factory
    finished_at = nullable(datetime_factory)
    navigation = enum_factory(ct.EduProgramSession.Navigation)
    item_opening_interval = factory.Faker('random_int', min=0, max=14)
    period = nullable(factory.Faker('random_int', min=0, max=10))
    state = enum_factory(ct.EduProgramSession.State)
    access_type = enum_factory(ct.EduProgramSession.AccessType)

    class Params:
        detailed = factory.Trait(
            in_process=count_factory,
            completed=count_factory,
            not_started=count_factory,
            total_listeners=count_factory,
        )

    class Meta:
        model = ct.EduProgramSession


class EduProgramSessionItemFactory(_BaseEduProgramItemFactory):

    class Params:
        # TODO: добавить недостающие фабрики типов контента
        detailed = factory.Trait(
            content=factory.LazyAttribute(
                lambda self: CourseFactory() if self.type is ct.EduProgramItem.Type.COURSE else None),
            course_session=factory.LazyAttribute(
                lambda self: (
                    CourseSessionFactory(id=self.content_id, course_id=self.content.id)
                    if self.type is ct.EduProgramItem.Type.COURSE else None
                )
            ),
        )

    class Meta:
        model = ct.EduProgramSessionItem
