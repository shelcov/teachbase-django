import pytest

from teachbase.client import types as ct

from teachbase.django.apps.courses.models import Course, CourseSession
from teachbase.django.apps.programs.controllers import ProgramSyncController
from teachbase.django.apps.programs.models import Program, ProgramSession

from tests.testlib import TZ_MSK, assert_fields, stariter, values_list


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return ProgramSyncController(client=teachbase_client)


def test_create(faker, sync_controller, ct_program_factory, ct_program_session_factory, ct_course_factory):
    started_at = faker.past_datetime(tzinfo=TZ_MSK)
    finished_at = faker.past_datetime(tzinfo=TZ_MSK)
    created_at = faker.past_datetime(tzinfo=TZ_MSK)
    updated_at = faker.past_datetime(tzinfo=TZ_MSK)
    program_1_dict = dict(
        id=11, name='Программа 1', description='Описание 1', started_at=started_at, finished_at=finished_at,
        infinitely=False, navigation=ct.Program.Navigation.INTERVAL,
        program_navigation=ct.Program.ProgramNavigation.SEQUENTIAL, finished=False,
        thumb_url='fake://thumb/1', cover_url='fake://cover/1', bg_url='fake://bg/1',
    )
    program_2_dict = dict(
        id=12, name='Программа 2', description=None, started_at=None, finished_at=None,
        infinitely=True, navigation=ct.Program.Navigation.FREE,
        program_navigation=ct.Program.ProgramNavigation.FREE, finished=True,
        thumb_url=None, cover_url=None, bg_url=None,
    )
    sync_controller.client.get_programs_iter.return_value = stariter(
        ct_program_factory(**program_1_dict), ct_program_factory(**program_2_dict))
    programs = {
        11: ct_program_factory(**program_1_dict, sessions=(
            ct_program_session_factory(
                id=11001, course_id=1101, name='Поток 1.1', started_at=started_at, finished_at=finished_at,
                infinitely=False, access_type=ct.ProgramSession.AccessType.PRIVY, finished=False,
                navigation=ct.ProgramSession.Navigation.INTERVAL, apply_url='fake://apply/1-1', deadline_soon=False,
                deadline_type=ct.ProgramSession.DeadlineType.HARD, period=10, position=2, course=ct_course_factory(
                    id=1101, name='Курс 1.1', description='Описание 1.1', thumb_url='fake://thumb/1-1',
                    cover_url='fake://cover/1-1', total_score=32, total_tasks=3, duration=10,
                    created_at=created_at, updated_at=updated_at,
                ),
            ),
            ct_program_session_factory(
                id=11002, course_id=1102, name='Поток 1.2', started_at=started_at, finished_at=finished_at,
                infinitely=False, access_type=ct.ProgramSession.AccessType.PRIVY, finished=False,
                navigation=ct.ProgramSession.Navigation.INTERVAL, apply_url='fake://apply/1-2', deadline_soon=False,
                deadline_type=ct.ProgramSession.DeadlineType.HARD, period=10, position=1, course=ct_course_factory(
                    id=1102, name='Курс 1.2', description=None, thumb_url=None, cover_url=None, total_score=10,
                    total_tasks=2, duration=None, created_at=created_at, updated_at=updated_at,
                ),
            ),
        )),
        12: ct_program_factory(**program_2_dict, sessions=(
            ct_program_session_factory(
                id=12001, course_id=1201, name='Поток 2.1', started_at=None, finished_at=None,
                infinitely=True, access_type=ct.ProgramSession.AccessType.PRIVY, finished=True,
                navigation=ct.ProgramSession.Navigation.FREE, apply_url='fake://apply/2-1', deadline_soon=False,
                deadline_type=ct.ProgramSession.DeadlineType.SOFT, period=None, position=1, course=ct_course_factory(
                    id=1201, name='Курс 2.1', description='Описание 2.1', thumb_url='fake://thumb/2-1',
                    cover_url='fake://cover/2-1', total_score=110, total_tasks=7, duration=None,
                    created_at=created_at, updated_at=updated_at,
                ),
            ),
            ct_program_session_factory(
                id=12002, course_id=1202, name='Поток 2.2', started_at=None, finished_at=None,
                infinitely=True, access_type=ct.ProgramSession.AccessType.PRIVY, finished=True,
                navigation=ct.ProgramSession.Navigation.FREE, apply_url='fake://apply/2-2', deadline_soon=False,
                deadline_type=ct.ProgramSession.DeadlineType.SOFT, period=None, position=2, course=ct_course_factory(
                    id=1202, name='Курс 2.2', description=None, thumb_url=None, cover_url='fake://cover/2-2',
                    total_score=45, total_tasks=6, duration=None, created_at=created_at, updated_at=updated_at,
                ),
            ),
        )),
    }
    sync_controller.client.get_program.side_effect = lambda tb_id: programs[tb_id]

    sync_controller.sync()

    assert_fields(
        Program.objects.order_by('tb_id'),
        dict(
            tb_id=11, name='Программа 1', description='Описание 1', started_at=started_at, finished_at=finished_at,
            infinitely=False, navigation=Program.Navigation.INTERVAL,
            program_navigation=Program.ProgramNavigation.SEQUENTIAL, finished=False, thumb_image='fake://thumb/1',
            cover_image='fake://cover/1', bg_image='fake://bg/1',
        ),
        dict(
            tb_id=12, name='Программа 2', description=None, started_at=None, finished_at=None, infinitely=True,
            navigation=Program.Navigation.FREE, program_navigation=Program.ProgramNavigation.FREE, finished=True,
            thumb_image=None, cover_image=None, bg_image=None,
        ),
        tb_deleted=False,
    )
    assert_fields(
        Course.objects.order_by('tb_id'),
        dict(
            tb_id=1101, name='Курс 1.1', description='Описание 1.1', thumb_image='fake://thumb/1-1',
            cover_image='fake://cover/1-1', total_score=32, total_tasks=3, duration=10,
        ),
        dict(
            tb_id=1102, name='Курс 1.2', description=None, thumb_image=None, cover_image=None, total_score=10,
            total_tasks=2, duration=None,
        ),
        dict(
            tb_id=1201, name='Курс 2.1', description='Описание 2.1', thumb_image='fake://thumb/2-1',
            cover_image='fake://cover/2-1', total_score=110, total_tasks=7, duration=None,
        ),
        dict(
            tb_id=1202, name='Курс 2.2', description=None, thumb_image=None, cover_image='fake://cover/2-2',
            total_score=45, total_tasks=6, duration=None, created_at=created_at, updated_at=updated_at,
        ),
        created_at=created_at, updated_at=updated_at, tb_deleted=False,
    )
    assert_fields(
        CourseSession.objects.order_by('tb_id'),
        dict(
            tb_id=11001, name='Поток 1.1', started_at=started_at, finished_at=finished_at, infinitely=False,
            finished=False, navigation=CourseSession.Navigation.INTERVAL, apply_url='fake://apply/1-1',
            deadline_soon=False, deadline_type=CourseSession.DeadlineType.HARD, period=10,
        ),
        dict(
            tb_id=11002, name='Поток 1.2', started_at=started_at, finished_at=finished_at, infinitely=False,
            finished=False, navigation=CourseSession.Navigation.INTERVAL, apply_url='fake://apply/1-2',
            deadline_soon=False, deadline_type=CourseSession.DeadlineType.HARD, period=10,
        ),
        dict(
            tb_id=12001, name='Поток 2.1', started_at=None, finished_at=None, infinitely=True, finished=True,
            navigation=CourseSession.Navigation.FREE, apply_url='fake://apply/2-1', deadline_soon=False,
            deadline_type=CourseSession.DeadlineType.SOFT, period=None,
        ),
        dict(
            tb_id=12002, name='Поток 2.2', started_at=None, finished_at=None, infinitely=True, finished=True,
            navigation=CourseSession.Navigation.FREE, apply_url='fake://apply/2-2', deadline_soon=False,
            deadline_type=CourseSession.DeadlineType.SOFT, period=None,
        ),
        access_type=CourseSession.AccessType.PRIVY, tb_deleted=False,
    )
    assert_fields(
        ProgramSession.objects.select_related().order_by('course_session__tb_id'),
        dict(program__tb_id=11, course_session__tb_id=11001, position=2),
        dict(program__tb_id=11, course_session__tb_id=11002, position=1),
        dict(program__tb_id=12, course_session__tb_id=12001, position=1),
        dict(program__tb_id=12, course_session__tb_id=12002, position=2),
    )


def test_update_restore(
    sync_controller, program_factory, program_session_factory, course_factory, course_session_factory,
    ct_program_factory, ct_program_session_factory, ct_course_factory,
):
    program_session_factory(
        course_session=course_session_factory(
            tb_id=1001, tb_deleted=True, course=course_factory(tb_id=101, tb_deleted=True, name='Курс_old')),
        program=program_factory(tb_id=1, tb_deleted=True, name='Программа_old'),
        position=1,
    )
    sync_controller.client.get_programs_iter.return_value = stariter(ct_program_factory(id=1, name='Программа_new'))
    sync_controller.client.get_program.return_value = ct_program_factory(id=1, name='Программа_new', sessions=(
        ct_program_session_factory(id=1001, course_id=101, name='Поток_new', course=ct_course_factory(
            id=101, name='Курс_new',
        )),
    ))

    sync_controller.sync()

    assert_fields(Program.objects.get(tb_id=1), name='Программа_new', tb_deleted=False)
    assert_fields(Course.objects.get(tb_id=101), name='Курс_new', tb_deleted=False)
    assert_fields(CourseSession.objects.get(tb_id=1001), name='Поток_new', tb_deleted=False)


def test_delete_reorder(
    sync_controller, program_factory, program_session_factory, course_factory, course_session_factory,
    ct_program_factory, ct_program_session_factory, ct_course_factory,
):
    program_1 = program_factory(tb_id=1)
    program_2 = program_factory(tb_id=2)
    course_1_1 = course_factory(tb_id=101)
    course_2_1 = course_factory(tb_id=201)
    course_2_2 = course_factory(tb_id=202)
    course_session_1_1 = course_session_factory(tb_id=1001, course=course_1_1)
    course_session_2_1 = course_session_factory(tb_id=2001, course=course_2_1)
    course_session_2_2 = course_session_factory(tb_id=2002, course=course_2_2)
    program_session_factory(course_session=course_session_1_1, program=program_1, position=1)
    program_session_factory(course_session=course_session_2_1, program=program_2, position=1)
    program_session_factory(course_session=course_session_2_2, program=program_2, position=2)
    sync_controller.client.get_programs_iter.return_value = stariter(ct_program_factory(id=2))
    sync_controller.client.get_program.return_value = ct_program_factory(id=2, sessions=(
        ct_program_session_factory(id=2002, course_id=202, course=ct_course_factory(id=202), position=1),
    ))

    sync_controller.sync()

    assert values_list(Program, 'tb_id', 'tb_deleted') == [(1, True), (2, False)]
    assert values_list(Course, 'tb_id', 'tb_deleted') == [(101, False), (201, False), (202, False)]
    assert values_list(CourseSession, 'tb_id', 'tb_deleted') == [(1001, True), (2001, True), (2002, False)]
    assert values_list(
        ProgramSession,
        'course_session__tb_id', 'program__tb_id', 'position', 'tb_deleted',
        order_by=['course_session__tb_id', 'position'],
    ) == [(1001, 1, 1, True), (2001, 2, 1, True), (2002, 2, 1, False)]
