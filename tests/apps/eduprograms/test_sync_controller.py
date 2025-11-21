import datetime

import pytest

from teachbase.client import types as ct

from teachbase.django.apps.courses.models import Course, CourseSession
from teachbase.django.apps.eduprograms.controllers import EduProgramSyncController
from teachbase.django.apps.eduprograms.models import (
    EduProgram, EduProgramItem, EduProgramSession, EduProgramSessionItem,
)

from tests.testlib import TZ_MSK, assert_fields, instance_from_dict, stariter, values_list


pytestmark = pytest.mark.django_db


CT_COURSE = ct.EduProgramItem.Type.COURSE
CT_WEBINAR = ct.EduProgramItem.Type.WEBINAR
CT_OFFLINE_EVENT = ct.EduProgramItem.Type.OFFLINE_EVENT

COURSE = EduProgramItem.Type.COURSE
WEBINAR = EduProgramItem.Type.WEBINAR
OFFLINE_EVENT = EduProgramItem.Type.OFFLINE_EVENT


@pytest.fixture
def sync_controller(teachbase_client):
    return EduProgramSyncController(client=teachbase_client)


def test_create_update(
    faker, sync_controller, edu_program_factory, edu_program_item_factory, edu_program_session_factory,
    edu_program_session_item_factory, course_factory, course_session_factory, ct_edu_program_factory,
    ct_edu_program_item_factory, ct_edu_program_session_factory, ct_edu_program_session_item_factory,
    ct_course_factory, ct_course_session_factory,
):
    dt_1 = faker.past_datetime(tzinfo=TZ_MSK)
    dt_2 = faker.past_datetime(tzinfo=TZ_MSK)
    program = edu_program_factory(tb_id=1, name='old_name', created_at=dt_1, updated_at=dt_1)
    course_1 = course_factory(tb_id=5001, name='old_name', created_at=dt_1, updated_at=dt_1)
    course_session_1_1 = course_session_factory(course=course_1, tb_id=50011, name='old_name')
    edu_program_item_factory(program=program, course=course_1, tb_id=11, name='old_name')
    session = edu_program_session_factory(program=program, tb_id=101, name='old_name')
    edu_program_session_item_factory(session=session, course_session=course_session_1_1, tb_id=1011, name='old_name')
    ct_edu_program_data = {
        1: dict(
            id=1, name='Программа 1', archived=True, success_score=23, total_score=120,
            bg_url='http://example.com/bg', icon_url=None, thumb_url='http://example.com/thumb',
            created_at=dt_1, updated_at=dt_1 + datetime.timedelta(days=1),
        ),
        2: dict(
            id=2, name='Программа 2', archived=False, success_score=2, total_score=10,
            bg_url=None, icon_url='http://example.com/icon', thumb_url=None,
            created_at=dt_2, updated_at=dt_2,
        ),
    }
    ct_course_1 = ct_course_factory(
        id=5001, name='Курс 1', total_score=10, created_at=dt_1, updated_at=dt_1 + datetime.timedelta(days=2))
    ct_course_2 = ct_course_factory(
        id=5002, name='Курс 2', total_score=33, created_at=dt_2, updated_at=dt_2 + datetime.timedelta(days=2))
    ct_program_item_data = {
        1: {
            11: dict(id=11, name='item_1_1', type=CT_COURSE, position=1, content=ct_course_1),
            12: dict(id=12, name='item_1_2', type=CT_WEBINAR, position=2, content=None),
            13: dict(id=13, name='item_1_3', type=CT_OFFLINE_EVENT, position=3, content=None),
        },
        2: {
            21: dict(id=21, name='item_2_1', type=CT_COURSE, position=1, content=ct_course_2),
            22: dict(id=22, name='item_2_2', type=CT_WEBINAR, position=2, content=None),
            23: dict(id=23, name='item_2_3', type=CT_OFFLINE_EVENT, position=3, content=None),
        },
    }
    ct_program_sessions = {
        1: [
            ct_edu_program_session_factory(
                id=101, name='session_1_1', started_at=datetime.datetime(2020, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
                finished_at=datetime.datetime(2020, 2, 1, 12, 0, 0, tzinfo=TZ_MSK),
                navigation=ct.EduProgramSession.Navigation.FREE, state=ct.EduProgramSession.State.ARCHIVED,
                access_type=ct.EduProgramSession.AccessType.AUTHORIZED,
            ),
            ct_edu_program_session_factory(
                id=102, name='session_1_2', started_at=datetime.datetime(2022, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
                finished_at=None, navigation=ct.EduProgramSession.Navigation.PROGRESS_SEQUENTIAL,
                state=ct.EduProgramSession.State.CURRENT, access_type=ct.EduProgramSession.AccessType.OPEN,
            ),
        ],
        2: [
            ct_edu_program_session_factory(
                id=201, name='session_2_1', started_at=datetime.datetime(2028, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
                finished_at=None, navigation=ct.EduProgramSession.Navigation.TIME_SEQUENTIAL,
                state=ct.EduProgramSession.State.PLANNED, access_type=ct.EduProgramSession.AccessType.PRIVY,
            ),
        ],
    }
    ct_program_session_item_data = {
        101: {
            1011: dict(
                id=1011, name='sitem_1_1_1', type=CT_COURSE, position=1, content=ct_course_1,
                course_session=ct_course_session_factory(id=50011, course_id=5001, name='csession_1_1'),
            ),
            1012: dict(id=1012, name='sitem_1_1_2', type=CT_WEBINAR, position=2, content=None, course_session=None),
            1013: dict(
                id=1013, name='sitem_1_1_3', type=CT_OFFLINE_EVENT, position=3, content=None, course_session=None),
        },
        102: {
            1021: dict(
                id=1021, name='sitem_1_2_1', type=CT_COURSE, position=1, content=ct_course_1,
                course_session=ct_course_session_factory(id=50012, course_id=5001, name='csession_1_2'),
            ),
            1022: dict(id=1022, name='sitem_1_2_2', type=CT_WEBINAR, position=2, content=None, course_session=None),
            1023: dict(
                id=1023, name='sitem_1_2_3', type=CT_OFFLINE_EVENT, position=3, content=None, course_session=None),
        },
        201: {
            2011: dict(
                id=2011, name='sitem_2_1_1', type=CT_COURSE, position=1, content=ct_course_2,
                course_session=ct_course_session_factory(id=50021, course_id=5002, name='csession_2_1'),
            ),
            2012: dict(id=2012, name='sitem_2_1_2', type=CT_WEBINAR, position=2, content=None, course_session=None),
            2013: dict(
                id=2013, name='sitem_2_1_3', type=CT_OFFLINE_EVENT, position=3, content=None, course_session=None),
        },
    }
    sync_controller.client.get_edu_programs_iter.return_value = (
        instance_from_dict(ct_edu_program_factory, data, exclude=['total_score', 'bg_url', 'icon_url', 'thumb_url'])
        for data in ct_edu_program_data.values()
    )
    sync_controller.client.get_edu_program.side_effect = (
        lambda program_id: instance_from_dict(ct_edu_program_factory, ct_edu_program_data[program_id]))
    sync_controller.client.get_edu_program_items_iter.side_effect = lambda program_id: (
        instance_from_dict(ct_edu_program_item_factory, data, exclude='content')
        for data in ct_program_item_data[program_id].values()
    )
    sync_controller.client.get_edu_program_item.side_effect = lambda program_id, item_id: instance_from_dict(
        ct_edu_program_item_factory, ct_program_item_data[program_id][item_id])
    sync_controller.client.get_edu_program_sessions_iter.side_effect = (
        lambda program_id: iter(ct_program_sessions[program_id]))
    sync_controller.client.get_edu_program_session_items_iter.side_effect = lambda program_id, session_id: (
        instance_from_dict(ct_edu_program_session_item_factory, data, exclude=['content', 'course_session'])
        for data in ct_program_session_item_data[session_id].values()
    )
    sync_controller.client.get_edu_program_session_item.side_effect = lambda program_id, session_id, item_id: (
        instance_from_dict(ct_edu_program_session_item_factory, ct_program_session_item_data[session_id][item_id]))

    sync_controller.sync()

    assert_fields(
        EduProgram.objects.order_by('tb_id'),
        dict(
            tb_id=1, name='Программа 1', archived=True, success_score=23, total_score=120,
            bg_image='http://example.com/bg', icon_image=None, thumb_image='http://example.com/thumb',
            created_at=dt_1, updated_at=dt_1 + datetime.timedelta(days=1),
        ),
        dict(
            tb_id=2, name='Программа 2', archived=False, success_score=2, total_score=10,
            bg_image=None, icon_image='http://example.com/icon', thumb_image=None,
            created_at=dt_2, updated_at=dt_2,
        ),
        tb_deleted=False,
    )
    assert_fields(
        EduProgramItem.objects.order_by('tb_id'),
        dict(tb_id=11, name='item_1_1', type=COURSE, position=1, course__tb_id=5001),
        dict(tb_id=12, name='item_1_2', type=WEBINAR, position=2, course=None),
        dict(tb_id=13, name='item_1_3', type=OFFLINE_EVENT, position=3, course=None),
        dict(tb_id=21, name='item_2_1', type=COURSE, position=1, course__tb_id=5002),
        dict(tb_id=22, name='item_2_2', type=WEBINAR, position=2, course=None),
        dict(tb_id=23, name='item_2_3', type=OFFLINE_EVENT, position=3, course=None),
        tb_deleted=False,
    )
    assert_fields(
        EduProgramSession.objects.order_by('tb_id'),
        dict(
            tb_id=101, program__tb_id=1, name='session_1_1',
            started_at=datetime.datetime(2020, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
            finished_at=datetime.datetime(2020, 2, 1, 12, 0, 0, tzinfo=TZ_MSK),
            navigation=EduProgramSession.Navigation.FREE, state=EduProgramSession.State.ARCHIVED,
            access_type=EduProgramSession.AccessType.AUTHORIZED,
        ),
        dict(
            tb_id=102, program__tb_id=1, name='session_1_2',
            started_at=datetime.datetime(2022, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
            finished_at=None, navigation=EduProgramSession.Navigation.PROGRESS_SEQUENTIAL,
            state=EduProgramSession.State.CURRENT, access_type=EduProgramSession.AccessType.OPEN,
        ),
        dict(
            tb_id=201, program__tb_id=2, name='session_2_1',
            started_at=datetime.datetime(2028, 1, 1, 12, 0, 0, tzinfo=TZ_MSK),
            finished_at=None, navigation=EduProgramSession.Navigation.TIME_SEQUENTIAL,
            state=EduProgramSession.State.PLANNED, access_type=EduProgramSession.AccessType.PRIVY,
        ),
        tb_deleted=False,
    )
    assert_fields(
        EduProgramSessionItem.objects.order_by('tb_id'),
        dict(tb_id=1011, name='sitem_1_1_1', type=COURSE, position=1, course_session__tb_id=50011),
        dict(tb_id=1012, name='sitem_1_1_2', type=WEBINAR, position=2, course_session=None),
        dict(tb_id=1013, name='sitem_1_1_3', type=OFFLINE_EVENT, position=3, course_session=None),
        dict(tb_id=1021, name='sitem_1_2_1', type=COURSE, position=1, course_session__tb_id=50012),
        dict(tb_id=1022, name='sitem_1_2_2', type=WEBINAR, position=2, course_session=None),
        dict(tb_id=1023, name='sitem_1_2_3', type=OFFLINE_EVENT, position=3, course_session=None),
        dict(tb_id=2011, name='sitem_2_1_1', type=COURSE, position=1, course_session__tb_id=50021),
        dict(tb_id=2012, name='sitem_2_1_2', type=WEBINAR, position=2, course_session=None),
        dict(tb_id=2013, name='sitem_2_1_3', type=OFFLINE_EVENT, position=3, course_session=None),
        tb_deleted=False,
    )
    assert_fields(
        Course.objects.order_by('tb_id'),
        dict(tb_id=5001, name='Курс 1', total_score=10, created_at=dt_1, updated_at=dt_1 + datetime.timedelta(days=2)),
        dict(tb_id=5002, name='Курс 2', total_score=33, created_at=dt_2, updated_at=dt_2 + datetime.timedelta(days=2)),
        tb_deleted=False,
    )
    assert_fields(
        CourseSession.objects.order_by('tb_id'),
        dict(tb_id=50011, course__tb_id=5001, name='csession_1_1'),
        dict(tb_id=50012, course__tb_id=5001, name='csession_1_2'),
        dict(tb_id=50021, course__tb_id=5002, name='csession_2_1'),
        tb_deleted=False,
    )


def test_delete_program(
    sync_controller, edu_program_factory, edu_program_item_factory, edu_program_session_factory,
    edu_program_session_item_factory, ct_edu_program_factory, ct_edu_program_item_factory,
    ct_edu_program_session_factory, ct_edu_program_session_item_factory,
):
    program_1 = edu_program_factory(tb_id=1)
    program_2 = edu_program_factory(tb_id=2)
    session_1 = edu_program_session_factory(program=program_1, tb_id=101)
    session_2 = edu_program_session_factory(program=program_2, tb_id=201)
    for pos in [1, 2]:
        edu_program_item_factory(program=program_1, type=COURSE, position=pos, tb_id=10 + pos)
        edu_program_item_factory(program=program_2, type=COURSE, position=pos, tb_id=20 + pos)
        edu_program_session_item_factory(session=session_1, type=COURSE, position=pos, tb_id=1010 + pos)
        edu_program_session_item_factory(session=session_2, type=COURSE, position=pos, tb_id=2010 + pos)
    sync_controller.client.get_edu_programs_iter.return_value = stariter(ct_edu_program_factory(id=2))
    sync_controller.client.get_edu_program.side_effect = (
        lambda program_id: ct_edu_program_factory(id=program_id, detailed=True))
    sync_controller.client.get_edu_program_items_iter.side_effect = lambda program_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=program_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_item.side_effect = (
        lambda program_id, item_id: ct_edu_program_item_factory(id=item_id, type=CT_COURSE, detailed=True))
    sync_controller.client.get_edu_program_sessions_iter.side_effect = (
        lambda program_id: stariter(ct_edu_program_session_factory(id=program_id * 100 + 1)))
    sync_controller.client.get_edu_program_session_items_iter.side_effect = lambda program_id, session_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=session_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_session_item.side_effect = (
        lambda program_id, session_id, item_id: ct_edu_program_session_item_factory(id=item_id, detailed=True))

    sync_controller.sync()

    assert values_list(EduProgram, 'tb_id', 'tb_deleted') == [(1, True), (2, False)]
    assert values_list(EduProgramItem, 'tb_id', 'tb_deleted') == [(11, True), (12, True), (21, False), (22, False)]
    assert values_list(EduProgramSession, 'tb_id', 'tb_deleted') == [(101, True), (201, False)]
    assert values_list(EduProgramSessionItem, 'tb_id', 'tb_deleted') == [
        (1011, True), (1012, True), (2011, False), (2012, False)]


def test_delete_session(
    sync_controller, edu_program_factory, edu_program_item_factory, edu_program_session_factory,
    edu_program_session_item_factory, ct_edu_program_factory, ct_edu_program_item_factory,
    ct_edu_program_session_factory, ct_edu_program_session_item_factory,
):
    program = edu_program_factory(tb_id=1)
    session_1 = edu_program_session_factory(program=program, tb_id=101)
    session_2 = edu_program_session_factory(program=program, tb_id=102)
    for pos in [1, 2]:
        edu_program_item_factory(program=program, type=COURSE, position=pos, tb_id=10 + pos)
        edu_program_session_item_factory(session=session_1, type=COURSE, position=pos, tb_id=1010 + pos)
        edu_program_session_item_factory(session=session_2, type=COURSE, position=pos, tb_id=1020 + pos)
    sync_controller.client.get_edu_programs_iter.return_value = stariter(ct_edu_program_factory(id=1))
    sync_controller.client.get_edu_program.side_effect = (
        lambda program_id: ct_edu_program_factory(id=program_id, detailed=True))
    sync_controller.client.get_edu_program_items_iter.side_effect = lambda program_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=program_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_item.side_effect = (
        lambda program_id, item_id: ct_edu_program_item_factory(id=item_id, type=CT_COURSE, detailed=True))
    sync_controller.client.get_edu_program_sessions_iter.side_effect = (
        lambda program_id: stariter(ct_edu_program_session_factory(id=program_id * 100 + 2)))
    sync_controller.client.get_edu_program_session_items_iter.side_effect = lambda program_id, session_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=session_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_session_item.side_effect = (
        lambda program_id, session_id, item_id: ct_edu_program_session_item_factory(id=item_id, detailed=True))

    sync_controller.sync()

    assert values_list(EduProgram, 'tb_id', 'tb_deleted') == [(1, False)]
    assert values_list(EduProgramItem, 'tb_id', 'tb_deleted') == [(11, False), (12, False)]
    assert values_list(EduProgramSession, 'tb_id', 'tb_deleted') == [(101, True), (102, False)]
    assert values_list(EduProgramSessionItem, 'tb_id', 'tb_deleted') == [
        (1011, True), (1012, True), (1021, False), (1022, False)]


def test_delete_item(
    sync_controller, edu_program_factory, edu_program_item_factory, edu_program_session_factory,
    edu_program_session_item_factory, ct_edu_program_factory, ct_edu_program_item_factory,
    ct_edu_program_session_factory, ct_edu_program_session_item_factory,
):
    program = edu_program_factory(tb_id=1)
    session = edu_program_session_factory(program=program, tb_id=101)
    for pos in [1, 2]:
        edu_program_item_factory(program=program, type=COURSE, position=pos, tb_id=10 + pos)
        edu_program_session_item_factory(session=session, type=COURSE, position=pos, tb_id=1010 + pos)
    sync_controller.client.get_edu_programs_iter.return_value = stariter(ct_edu_program_factory(id=1))
    sync_controller.client.get_edu_program.side_effect = (
        lambda program_id: ct_edu_program_factory(id=program_id, detailed=True))
    sync_controller.client.get_edu_program_items_iter.side_effect = (
        lambda program_id: stariter(ct_edu_program_item_factory(type=CT_COURSE, id=program_id * 10 + 2)))
    sync_controller.client.get_edu_program_item.side_effect = (
        lambda program_id, item_id: ct_edu_program_item_factory(id=item_id, type=CT_COURSE, detailed=True))
    sync_controller.client.get_edu_program_sessions_iter.side_effect = (
        lambda program_id: stariter(ct_edu_program_session_factory(id=program_id * 100 + 1)))
    sync_controller.client.get_edu_program_session_items_iter.side_effect = lambda program_id, session_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=session_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_session_item.side_effect = (
        lambda program_id, session_id, item_id: ct_edu_program_session_item_factory(id=item_id, detailed=True))

    sync_controller.sync()

    assert values_list(EduProgram, 'tb_id', 'tb_deleted') == [(1, False)]
    assert values_list(EduProgramItem, 'tb_id', 'tb_deleted') == [(11, True), (12, False)]
    assert values_list(EduProgramSession, 'tb_id', 'tb_deleted') == [(101, False)]
    assert values_list(EduProgramSessionItem, 'tb_id', 'tb_deleted') == [(1011, False), (1012, False)]


def test_delete_session_item(
    sync_controller, edu_program_factory, edu_program_item_factory, edu_program_session_factory,
    edu_program_session_item_factory, ct_edu_program_factory, ct_edu_program_item_factory,
    ct_edu_program_session_factory, ct_edu_program_session_item_factory,
):
    program = edu_program_factory(tb_id=1)
    session = edu_program_session_factory(program=program, tb_id=101)
    for pos in [1, 2]:
        edu_program_item_factory(program=program, type=COURSE, position=pos, tb_id=10 + pos)
        edu_program_session_item_factory(session=session, type=COURSE, position=pos, tb_id=1010 + pos)
    sync_controller.client.get_edu_programs_iter.return_value = stariter(ct_edu_program_factory(id=1))
    sync_controller.client.get_edu_program.side_effect = (
        lambda program_id: ct_edu_program_factory(id=program_id, detailed=True))
    sync_controller.client.get_edu_program_items_iter.side_effect = lambda program_id: (
        ct_edu_program_item_factory(position=pos, type=CT_COURSE, id=program_id * 10 + pos) for pos in [1, 2])
    sync_controller.client.get_edu_program_item.side_effect = (
        lambda program_id, item_id: ct_edu_program_item_factory(id=item_id, type=CT_COURSE, detailed=True))
    sync_controller.client.get_edu_program_sessions_iter.side_effect = (
        lambda program_id: stariter(ct_edu_program_session_factory(id=program_id * 100 + 1)))
    sync_controller.client.get_edu_program_session_items_iter.side_effect = lambda program_id, session_id: stariter(
        ct_edu_program_item_factory(type=CT_COURSE, id=session_id * 10 + 2))
    sync_controller.client.get_edu_program_session_item.side_effect = (
        lambda program_id, session_id, item_id: ct_edu_program_session_item_factory(id=item_id, detailed=True))

    sync_controller.sync()

    assert values_list(EduProgram, 'tb_id', 'tb_deleted') == [(1, False)]
    assert values_list(EduProgramItem, 'tb_id', 'tb_deleted') == [(11, False), (12, False)]
    assert values_list(EduProgramSession, 'tb_id', 'tb_deleted') == [(101, False)]
    assert values_list(EduProgramSessionItem, 'tb_id', 'tb_deleted') == [(1011, True), (1012, False)]
