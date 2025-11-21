import factory

from teachbase.django.apps.courses.models import CourseEntity, CourseSession
from teachbase.django.apps.customfields.models import CustomField
from teachbase.django.apps.eduprograms.models import EduProgramItem, EduProgramSession
from teachbase.django.apps.programs.models import Program

from .common import (
    bool_factory, datetime_factory, duration_factory, email_factory, enum_factory, first_name_factory,
    last_name_factory, name_factory, nullable, one_of, phone_factory, position_factory, role_id_factory, score_factory,
    tb_id_factory, text_factory, url_factory,
)


class UserFactory(factory.django.DjangoModelFactory):
    first_name = one_of(first_name_factory, '')
    last_name = one_of(last_name_factory, '')
    email = one_of(email_factory, '')
    phone = factory.Maybe('email', one_of(phone_factory, ''), phone_factory)
    role_id = role_id_factory
    password = ''
    created_at = datetime_factory
    updated_at = datetime_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'users.User'


class LabelGroupFactory(factory.django.DjangoModelFactory):
    name = name_factory
    created_at = nullable(datetime_factory)
    updated_at = nullable(datetime_factory)
    tb_id = tb_id_factory

    class Meta:
        model = 'labels.LabelGroup'


class LabelFactory(factory.django.DjangoModelFactory):
    name = name_factory
    group = factory.SubFactory(LabelGroupFactory)
    created_at = nullable(datetime_factory)
    updated_at = nullable(datetime_factory)
    tb_id = tb_id_factory

    class Meta:
        model = 'labels.Label'


class CustomFieldFactory(factory.django.DjangoModelFactory):
    name = name_factory
    type = enum_factory(CustomField.Type)
    position = position_factory
    visible = bool_factory
    editable = bool_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'customfields.CustomField'


class CourseFactory(factory.django.DjangoModelFactory):
    name = name_factory
    description = nullable(text_factory)
    thumb_image = nullable(factory.django.ImageField())
    cover_image = nullable(factory.django.ImageField())
    total_score = score_factory
    total_tasks = factory.Faker('random_int', min=0, max=10)
    duration = nullable(duration_factory)
    created_at = datetime_factory
    updated_at = datetime_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'courses.Course'


class CourseSectionFactory(factory.django.DjangoModelFactory):
    course = factory.SubFactory(CourseFactory)
    position = position_factory
    name = name_factory
    draft = bool_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'courses.CourseSection'


class CourseEntityFactory(factory.django.DjangoModelFactory):
    section = factory.SubFactory(CourseSectionFactory)
    position = position_factory
    name = name_factory
    type = enum_factory(CourseEntity.Type)
    tb_id = tb_id_factory

    class Meta:
        model = 'courses.CourseEntity'


class CourseSessionFactory(factory.django.DjangoModelFactory):
    course = factory.SubFactory(CourseFactory)
    name = name_factory
    started_at = nullable(datetime_factory)
    finished_at = nullable(datetime_factory)
    access_type = enum_factory(CourseSession.AccessType)
    infinitely = bool_factory
    period = nullable(factory.Faker('random_int', min=0, max=100, step=5))
    navigation = nullable(enum_factory(CourseSession.Navigation))
    finished = bool_factory
    deadline_type = enum_factory(CourseSession.DeadlineType)
    deadline_soon = bool_factory
    apply_url = url_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'courses.CourseSession'


class ProgramFactory(factory.django.DjangoModelFactory):
    name = name_factory
    description = nullable(text_factory)
    started_at = nullable(datetime_factory)
    finished_at = nullable(datetime_factory)
    infinitely = bool_factory
    navigation = enum_factory(Program.Navigation)
    program_navigation = enum_factory(Program.ProgramNavigation)
    finished = bool_factory
    thumb_image = nullable(factory.django.ImageField())
    cover_image = nullable(factory.django.ImageField())
    bg_image = nullable(factory.django.ImageField())
    tb_id = tb_id_factory

    class Meta:
        model = 'programs.Program'


class ProgramSessionFactory(factory.django.DjangoModelFactory):
    course_session = factory.SubFactory(CourseSessionFactory)
    program = factory.SubFactory(ProgramFactory)
    position = position_factory

    class Meta:
        model = 'programs.ProgramSession'


class EduProgramFactory(factory.django.DjangoModelFactory):
    name = name_factory
    archived = bool_factory
    success_score = score_factory
    total_score = score_factory
    icon_image = nullable(factory.django.ImageField())
    thumb_image = nullable(factory.django.ImageField())
    bg_image = nullable(factory.django.ImageField())
    created_at = datetime_factory
    updated_at = datetime_factory
    tb_id = tb_id_factory

    class Meta:
        model = 'eduprograms.EduProgram'


class _BaseEduProgramItemFactory(factory.django.DjangoModelFactory):
    position = position_factory
    name = name_factory
    type = enum_factory(EduProgramItem.Type)
    tb_id = tb_id_factory


class EduProgramItemFactory(_BaseEduProgramItemFactory):
    program = factory.SubFactory(EduProgramFactory)
    course = factory.LazyAttribute(lambda self: CourseFactory() if self.type is EduProgramItem.Type.COURSE else None)

    class Meta:
        model = 'eduprograms.EduProgramItem'


class EduProgramSessionFactory(factory.django.DjangoModelFactory):
    program = factory.SubFactory(EduProgramFactory)
    name = name_factory
    started_at = datetime_factory
    finished_at = nullable(datetime_factory)
    navigation = enum_factory(EduProgramSession.Navigation)
    state = enum_factory(EduProgramSession.State)
    access_type = enum_factory(EduProgramSession.AccessType)
    tb_id = tb_id_factory

    class Meta:
        model = 'eduprograms.EduProgramSession'


class EduProgramSessionItemFactory(_BaseEduProgramItemFactory):
    session = factory.SubFactory(EduProgramSessionFactory)
    course_session = factory.LazyAttribute(
        lambda self: CourseSessionFactory() if self.type is EduProgramItem.Type.COURSE else None)

    class Meta:
        model = 'eduprograms.EduProgramSessionItem'
