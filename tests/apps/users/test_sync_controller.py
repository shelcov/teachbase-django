import pytest

from teachbase.django.apps.users.controllers import UserSyncController
from teachbase.django.apps.users.models import User

from tests.testlib import TZ_MSK, assert_fields, stariter


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return UserSyncController(client=teachbase_client, sync_user_labels=False, sync_user_custom_fields=False)


def test_create_update(faker, sync_controller, user_factory, ct_user_factory):
    created_at_1 = faker.past_datetime(tzinfo=TZ_MSK)
    updated_at_1 = faker.past_datetime(tzinfo=TZ_MSK)
    created_at_2 = faker.past_datetime(tzinfo=TZ_MSK)
    updated_at_2 = faker.past_datetime(tzinfo=TZ_MSK)
    old_user = user_factory(tb_id=1, first_name='oldname', last_name='oldname')
    sync_controller.client.get_users_iter.return_value = stariter(
        ct_user_factory(
            id=1, email='bob@example.com', phone='79001234567', first_name='Роберт', last_name='Си', role_id=1,
            is_active=True, is_locked=False, created_at=created_at_1, updated_at=updated_at_1, external_id='deadbeef',
        ),
        ct_user_factory(
            id=2, email=None, phone='79991114477', first_name='Анна', last_name=None, role_id=2,
            is_active=True, is_locked=True, created_at=created_at_2, updated_at=updated_at_2, external_id=None,
        ),
    )

    sync_controller.sync()

    assert User.objects.count() == 2
    old_user.refresh_from_db()
    assert_fields(
        old_user,
        username='bob@example.com', email='bob@example.com', phone='79001234567', first_name='Роберт', last_name='Си',
        role_id=1, is_active=True, created_at=created_at_1, updated_at=updated_at_1,
    )
    assert_fields(
        User.objects.get(tb_id=2),
        username='79991114477', email='', phone='79991114477', first_name='Анна', last_name='', role_id=2,
        is_active=False, created_at=created_at_2, updated_at=updated_at_2,
    )


def test_delete(sync_controller, user_factory, ct_user_factory):
    user_1 = user_factory(tb_id=1)
    user_2 = user_factory(tb_id=2)
    sync_controller.client.get_users_iter.return_value = stariter(ct_user_factory(id=2))

    sync_controller.sync()

    assert User.objects.count() == 2
    user_1.refresh_from_db()
    assert user_1.tb_deleted
    user_2.refresh_from_db()
    assert not user_2.tb_deleted


def test_restore(sync_controller, user_factory, ct_user_factory):
    user_1 = user_factory(tb_id=1, tb_deleted=True)
    user_2 = user_factory(tb_id=2)
    sync_controller.client.get_users_iter.return_value = stariter(ct_user_factory(id=1), ct_user_factory(id=2))

    sync_controller.sync()

    assert User.objects.count() == 2
    user_1.refresh_from_db()
    assert not user_1.tb_deleted
    user_2.refresh_from_db()
    assert not user_2.tb_deleted


@pytest.mark.parametrize('is_active,is_locked,expected', [
    (True, False, True),
    (False, False, False),
    (True, True, False),
    (False, False, False),
])
def test_is_active(sync_controller, ct_user_factory, is_active, is_locked, expected):
    sync_controller.client.get_users_iter.return_value = stariter(
        ct_user_factory(id=1, is_active=is_active, is_locked=is_locked))

    sync_controller.sync()

    assert User.objects.get(tb_id=1).is_active is expected
