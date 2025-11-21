import pytest

from teachbase.django.apps.labels.controllers import LabelGroupSyncController
from teachbase.django.apps.labels.models import Label, LabelGroup

from tests.testlib import TZ_MSK, assert_fields, factory_sequence, values_list


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return LabelGroupSyncController(client=teachbase_client)


def test_create_update(
    faker, sync_controller, label_group_factory, label_factory, ct_label_group_factory, ct_label_factory,
):
    label_factory(tb_id=11, group=label_group_factory(tb_id=1))
    group_created_at = faker.past_datetime(tzinfo=TZ_MSK)
    group_updated_at = faker.past_datetime(tzinfo=TZ_MSK)
    label_created_at = faker.past_datetime(tzinfo=TZ_MSK)
    label_updated_at = faker.past_datetime(tzinfo=TZ_MSK)
    sync_controller.client.get_label_groups.return_value = [
        ct_label_group_factory(
            id=1, name='группа 1', created_at=group_created_at, updated_at=group_updated_at,
            labels=(
                ct_label_factory(id=11, name='группа 1.1', group_id=1, created_at=None, updated_at=None),
                ct_label_factory(
                    id=12, name='группа 1.2', group_id=1, created_at=label_created_at, updated_at=label_updated_at),
            ),
        ),
        ct_label_group_factory(
            id=2, name='группа 2', created_at=None, updated_at=None,
            labels=(
                ct_label_factory(id=21, name='группа 2.1', group_id=2, created_at=None, updated_at=None),
                ct_label_factory(id=22, name='группа 2.2', group_id=2, created_at=None, updated_at=None),
            ),
        ),
    ]

    sync_controller.sync()

    assert_fields(
        LabelGroup.objects.order_by('tb_id'),
        dict(tb_id=1, name='группа 1', created_at=group_created_at, updated_at=group_updated_at),
        dict(tb_id=2, name='группа 2', created_at=None, updated_at=None),
        tb_deleted=False,
    )
    group_1 = LabelGroup.objects.get(tb_id=1)
    group_2 = LabelGroup.objects.get(tb_id=2)
    assert_fields(
        Label.objects.order_by('tb_id'),
        dict(tb_id=11, name='группа 1.1', created_at=None, updated_at=None, group=group_1),
        dict(tb_id=12, name='группа 1.2', created_at=label_created_at, updated_at=label_updated_at, group=group_1),
        dict(tb_id=21, name='группа 2.1', created_at=None, updated_at=None, group=group_2),
        dict(tb_id=22, name='группа 2.2', created_at=None, updated_at=None, group=group_2),
        tb_deleted=False,
    )


def test_delete_group(sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory):
    group_1 = label_group_factory(tb_id=1)
    group_2 = label_group_factory(tb_id=2)
    label_factory.create_batch(2, tb_id=factory_sequence(11, 12), group=group_1)
    label_factory.create_batch(3, tb_id=factory_sequence(21, 22, 23), group=group_2)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(
        id=2, labels=tuple(ct_label_factory.create_batch(3, id=factory_sequence(21, 22, 23), group_id=2)))]

    sync_controller.sync()

    assert LabelGroup.objects.get(tb_id=1).tb_deleted
    assert not LabelGroup.objects.get(tb_id=2).tb_deleted
    assert values_list(Label.objects.filter(group__tb_id=1), 'tb_deleted') == [True] * 2
    assert values_list(Label.objects.filter(group__tb_id=2), 'tb_deleted') == [False] * 3


def test_delete_label(sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory):
    group_1 = label_group_factory(tb_id=1)
    group_2 = label_group_factory(tb_id=2)
    label_factory.create_batch(2, tb_id=factory_sequence(11, 12), group=group_1)
    label_factory.create_batch(3, tb_id=factory_sequence(21, 22, 23), group=group_2)
    sync_controller.client.get_label_groups.return_value = [
        ct_label_group_factory(
            id=1, labels=tuple(ct_label_factory.create_batch(2, id=factory_sequence(11, 12), group_id=1))),
        ct_label_group_factory(
            id=2, labels=tuple(ct_label_factory.create_batch(2, id=factory_sequence(21, 23), group_id=2))),
    ]

    sync_controller.sync()

    assert not LabelGroup.objects.get(tb_id=1).tb_deleted
    assert not LabelGroup.objects.get(tb_id=2).tb_deleted
    assert values_list(Label.objects.filter(group__tb_id=1), 'tb_deleted') == [False] * 2
    assert values_list(Label.objects.filter(group__tb_id=2), 'tb_deleted') == [False, True, False]


def test_restore(sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory):
    group_1 = label_group_factory(tb_id=1, tb_deleted=True)
    group_2 = label_group_factory(tb_id=2)
    label_factory.create_batch(2, tb_id=factory_sequence(11, 12), group=group_1)
    label_factory.create_batch(
        3, tb_id=factory_sequence(21, 22, 23), tb_deleted=factory_sequence(False, True, False), group=group_2)
    sync_controller.client.get_label_groups.return_value = [
        ct_label_group_factory(
            id=1, labels=tuple(ct_label_factory.create_batch(2, id=factory_sequence(11, 12), group_id=1))),
        ct_label_group_factory(
            id=2, labels=tuple(ct_label_factory.create_batch(3, id=factory_sequence(21, 22, 23), group_id=2))),
    ]

    sync_controller.sync()

    assert not LabelGroup.objects.get(tb_id=1).tb_deleted
    assert not LabelGroup.objects.get(tb_id=2).tb_deleted
    assert values_list(Label.objects.filter(group__tb_id=1), 'tb_deleted') == [False] * 2
    assert values_list(Label.objects.filter(group__tb_id=2), 'tb_deleted') == [False] * 3
