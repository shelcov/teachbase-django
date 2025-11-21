import pytest

from teachbase.client import types as ct

from teachbase.django.apps.courses.controllers import CourseSyncController
from teachbase.django.apps.courses.models import Course, CourseEntity, CourseSection, CourseSession

from tests.testlib import TZ_MSK, assert_fields, factory_sequence, stariter, values_list


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return CourseSyncController(client=teachbase_client)


def test_create_update(
    faker, sync_controller, course_factory, course_section_factory, course_entity_factory, course_session_factory,
    ct_course_factory, ct_course_section_factory, ct_material_factory, ct_poll_factory, ct_course_session_factory,
):
    created_at = faker.past_datetime(tzinfo=TZ_MSK)
    updated_at = faker.past_datetime(tzinfo=TZ_MSK)
    course = course_factory(tb_id=12, name='course old name')
    section = course_section_factory(course=course, tb_id=2001, name='section old name', position=1, draft=False)
    course_entity_factory(section=section, position=1, type=CourseEntity.Type.POLL, tb_id=5001, name='poll old name')
    course_entity_factory(
        section=section, position=2, type=CourseEntity.Type.MATERIAL, tb_id=5002, name='material old name')
    course_session_factory(course=course, tb_id=201, name='session old name')
    ct_course_data = {
        11: dict(
            name='Курс', description='Описание', thumb_url='fake://thumb', cover_url='fake://cover',
            total_score=32, total_tasks=3, duration=10, created_at=created_at, updated_at=updated_at,
        ),
        12: dict(name='course new name', thumb_url=None, cover_url=None),
    }
    ct_course_sections = {
        11: (
            ct_course_section_factory(id=1001, course_id=11, position=1, name='Секция 1', draft=False),
            ct_course_section_factory(id=1002, course_id=11, position=2, name='Секция 2', draft=True),
        ),
        12: (
            ct_course_section_factory(id=2001, course_id=12, position=1, name='section new name', draft=True, entities=(
                ct_material_factory(id=5002, section_position=2, name='material new name'),
                ct_poll_factory(id=5001, section_position=1, name='poll new name'),
            )),
        ),
    }
    sync_controller.client.get_courses_iter.return_value = stariter(
        ct_course_factory(id=11, **ct_course_data[11]),
        ct_course_factory(id=12, **ct_course_data[12]),
    )
    sync_controller.client.get_course.side_effect = lambda course_id: ct_course_factory(
        id=course_id, sections=ct_course_sections[course_id], **ct_course_data[course_id])
    ct_course_sessions = {
        11: [ct_course_session_factory(
            id=101, course_id=11, name='Поток', started_at=None, finished_at=None,
            access_type=ct.CourseSession.AccessType.AUTHORIZED, infinitely=True, period=None,
            navigation=ct.CourseSession.Navigation.SEQUENTIAL, finished=False,
            deadline_type=ct.CourseSession.DeadlineType.HARD, deadline_soon=False,
        )],
        12: [ct_course_session_factory(id=201, course_id=11, name='session new name')],
    }
    sync_controller.client.get_course_sessions_iter.side_effect = lambda course_id: iter(ct_course_sessions[course_id])

    sync_controller.sync()

    assert_fields(
        Course.objects.order_by('tb_id'),
        dict(
            tb_id=11, name='Курс', description='Описание',
            thumb_image='fake://thumb', cover_image='fake://cover',
            total_score=32, total_tasks=3, duration=10, created_at=created_at, updated_at=updated_at,
        ),
        dict(tb_id=12, name='course new name'),
        tb_deleted=False,
    )
    assert_fields(
        CourseSection.objects.order_by('course__tb_id', 'position'),
        dict(course__tb_id=11, position=1, tb_id=1001, name='Секция 1', draft=False),
        dict(course__tb_id=11, position=2, tb_id=1002, name='Секция 2', draft=True),
        dict(course__tb_id=12, position=1, tb_id=2001, name='section new name', draft=True),
        tb_deleted=False,
    )
    assert_fields(
        CourseEntity.objects.order_by('position'),
        dict(section__tb_id=2001, position=1, tb_id=5001, type=CourseEntity.Type.POLL, name='poll new name'),
        dict(section__tb_id=2001, position=2, tb_id=5002, type=CourseEntity.Type.MATERIAL, name='material new name'),
        tb_deleted=False,
    )
    assert_fields(
        CourseSession.objects.order_by('tb_id'),
        dict(
            tb_id=101, course=Course.objects.get(tb_id=11), name='Поток', started_at=None, finished_at=None,
            access_type=CourseSession.AccessType.AUTHORIZED, infinitely=True, period=None,
            navigation=CourseSession.Navigation.SEQUENTIAL, finished=False,
            deadline_type=CourseSession.DeadlineType.HARD, deadline_soon=False,
        ),
        dict(tb_id=201, name='session new name'),
        tb_deleted=False,
    )


def test_delete_course(
    sync_controller, course_session_factory, course_factory, course_section_factory, course_entity_factory,
    ct_course_factory, ct_course_section_factory, ct_poll_factory, ct_course_session_factory,
):
    POLL = CourseEntity.Type.POLL
    course_1 = course_factory(tb_id=1)
    course_2 = course_factory(tb_id=2)
    section_1 = course_section_factory(tb_id=101, position=1, course=course_1)
    section_2 = course_section_factory(tb_id=201, position=2, course=course_2)
    course_section_factory.create_batch(
        2, tb_id=factory_sequence(102, 103), position=factory_sequence(2, 3), course=course_1)
    course_section_factory.create_batch(
        2, tb_id=factory_sequence(202, 203), position=factory_sequence(1, 3), course=course_2)
    course_entity_factory.create_batch(
        3, tb_id=factory_sequence(1001, 1002, 1003), position=factory_sequence(1, 2, 3), section=section_1, type=POLL)
    course_entity_factory.create_batch(
        3, tb_id=factory_sequence(2001, 2002, 2003), position=factory_sequence(1, 2, 3), section=section_2, type=POLL)
    course_session_factory.create_batch(2, tb_id=factory_sequence(11, 12), course=course_1)
    course_session_factory.create_batch(3, tb_id=factory_sequence(21, 22, 23), course=course_2)
    sync_controller.client.get_courses_iter.return_value = stariter(ct_course_factory(id=2))
    ct_course_sections = {
        2: (
            ct_course_section_factory(id=201, position=1, course_id=2, entities=(
                ct_poll_factory(id=2001, section_position=1),
                ct_poll_factory(id=2002, section_position=2),
                ct_poll_factory(id=2003, section_position=3),
            )),
            ct_course_section_factory(id=202, position=2, course_id=2),
            ct_course_section_factory(id=203, position=3, course_id=2),
        ),
    }
    sync_controller.client.get_course.side_effect = lambda course_id: ct_course_factory(
        id=course_id, sections=ct_course_sections[course_id])
    ct_course_sessions = {
        2: [ct_course_session_factory(id=21), ct_course_session_factory(id=23), ct_course_session_factory(id=22)],
    }
    sync_controller.client.get_course_sessions_iter.side_effect = lambda course_id: iter(ct_course_sessions[course_id])

    sync_controller.sync()

    assert Course.objects.get(tb_id=1).tb_deleted
    assert not Course.objects.get(tb_id=2).tb_deleted
    assert values_list(CourseSection.objects.filter(course__tb_id=1), 'tb_deleted') == [True] * 3
    assert values_list(CourseSection.objects.filter(course__tb_id=2), 'tb_deleted') == [False] * 3
    assert values_list(CourseEntity.objects.filter(section__course__tb_id=1), 'tb_deleted') == [True] * 3
    assert values_list(CourseEntity.objects.filter(section__course__tb_id=2), 'tb_deleted') == [False] * 3
    assert values_list(CourseSession.objects.filter(course__tb_id=1), 'tb_deleted') == [True] * 2
    assert values_list(CourseSession.objects.filter(course__tb_id=2), 'tb_deleted') == [False] * 3


def test_delete_course_session(
    sync_controller, course_session_factory, course_factory, course_section_factory, course_entity_factory,
    ct_course_factory, ct_course_section_factory, ct_poll_factory, ct_course_session_factory,
):
    course_1 = course_factory(tb_id=1)
    course_2 = course_factory(tb_id=2)
    sections = course_section_factory.create_batch(3, tb_id=factory_sequence(101, 102, 103), course=course_1)
    course_entity_factory.create_batch(
        3, tb_id=factory_sequence(1001, 1002, 1003), type=CourseEntity.Type.POLL, position=factory_sequence(1, 2, 3),
        section=sections[0],
    )
    course_section_factory.create_batch(2, tb_id=factory_sequence(201, 202), course=course_2)
    course_session_factory.create_batch(3, tb_id=factory_sequence(11, 12, 13), course=course_1)
    course_session_factory.create_batch(3, tb_id=factory_sequence(21, 22, 23), course=course_2)
    sync_controller.client.get_courses_iter.return_value = stariter(ct_course_factory(id=2), ct_course_factory(id=1))
    ct_course_sections = {
        1: (
            ct_course_section_factory(id=101, course_id=1, entities=(
                ct_poll_factory(section_position=1, id=1001),
                ct_poll_factory(section_position=2, id=1002),
                ct_poll_factory(section_position=3, id=1003),
            )),
            ct_course_section_factory(id=102, course_id=1),
            ct_course_section_factory(id=103, course_id=1),
        ),
        2: (ct_course_section_factory(id=201, course_id=2), ct_course_section_factory(id=202, course_id=2)),
    }
    sync_controller.client.get_course.side_effect = lambda course_id: ct_course_factory(
        id=course_id, sections=ct_course_sections[course_id])
    ct_course_sessions = {
        1: [ct_course_session_factory(id=11), ct_course_session_factory(id=12)],
        2: [ct_course_session_factory(id=21), ct_course_session_factory(id=23)],
    }
    sync_controller.client.get_course_sessions_iter.side_effect = lambda course_id: iter(ct_course_sessions[course_id])

    sync_controller.sync()

    assert not Course.objects.get(tb_id=1).tb_deleted
    assert not Course.objects.get(tb_id=2).tb_deleted
    assert values_list(CourseSection, 'tb_deleted') == [False] * 5
    assert values_list(CourseEntity, 'tb_deleted') == [False] * 3
    assert values_list(CourseSession.objects.filter(course__tb_id=1), 'tb_deleted') == [False, False, True]
    assert values_list(CourseSession.objects.filter(course__tb_id=2), 'tb_deleted') == [False, True, False]


def test_restore(
    sync_controller, course_session_factory, course_factory, course_section_factory, course_entity_factory,
    ct_course_factory, ct_course_section_factory, ct_scorm_factory, ct_course_session_factory,
):
    course_1 = course_factory(tb_id=1, tb_deleted=True)
    section_1 = course_section_factory(course=course_1, tb_id=101, tb_deleted=True)
    course_entity_factory(section=section_1, tb_id=1001, type=CourseEntity.Type.SCORM, tb_deleted=True)

    course_2 = course_factory(tb_id=2)
    course_session_factory.create_batch(2, tb_id=factory_sequence(11, 12), course=course_1)
    course_session_factory.create_batch(
        3, tb_id=factory_sequence(21, 22, 23), tb_deleted=factory_sequence(False, True, False), course=course_2)
    sync_controller.client.get_courses_iter.return_value = stariter(ct_course_factory(id=2), ct_course_factory(id=1))
    ct_course_sections = {
        1: (ct_course_section_factory(course_id=1, id=101, entities=(ct_scorm_factory(id=1001),)),),
        2: (),
    }
    sync_controller.client.get_course.side_effect = lambda course_id: ct_course_factory(
        id=course_id, sections=ct_course_sections[course_id])
    ct_course_sessions = {
        1: [ct_course_session_factory(id=11), ct_course_session_factory(id=12)],
        2: [ct_course_session_factory(id=21), ct_course_session_factory(id=22), ct_course_session_factory(id=23)],
    }
    sync_controller.client.get_course_sessions_iter.side_effect = lambda course_id: iter(ct_course_sessions[course_id])

    sync_controller.sync()

    assert not Course.objects.get(tb_id=1).tb_deleted
    assert not Course.objects.get(tb_id=2).tb_deleted
    assert not CourseSection.objects.get(course__tb_id=1).tb_deleted
    assert not CourseEntity.objects.get(section__course__tb_id=1).tb_deleted
    assert values_list(CourseSession.objects.filter(course__tb_id=1), 'tb_deleted') == [False] * 2
    assert values_list(CourseSession.objects.filter(course__tb_id=2), 'tb_deleted') == [False] * 3
