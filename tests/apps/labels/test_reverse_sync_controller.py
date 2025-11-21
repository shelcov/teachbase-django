from unittest.mock import call

import pytest

from teachbase.django.apps.labels.controllers import LabelGroupReverseSyncController
from teachbase.django.apps.labels.models import Label

from tests.testlib import assert_fields, values_list


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return LabelGroupReverseSyncController(client=teachbase_client)


def test_create_group(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    label_group_factory(name='deleted group', tb_id=8888, tb_deleted=True)
    old_group = label_group_factory(name='old group', tb_id=1)
    new_group = label_group_factory(name='new group', tb_id=None, created_at=None, updated_at=None)
    new_label_ids = []
    for idx in range(1, 4):
        label_factory(group=old_group, name=f'old label {idx}', tb_id=10 + idx)
        new_label_ids.append(
            label_factory(group=new_group, name=f'new label {idx}', tb_id=None, created_at=None, updated_at=None).id)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='old group', labels=(
        ct_label_factory(id=11, name='old label 1'),
        ct_label_factory(id=12, name='old label 2'),
        ct_label_factory(id=13, name='old label 3'),
    ))]
    label_group_id_iter = iter(range(2, 100))
    sync_controller.client.create_label_group.side_effect = lambda name: ct_label_group_factory(
        id=next(label_group_id_iter), name=name, created_at=msk_now, updated_at=msk_now)
    label_id_iter = iter(range(21, 100))
    sync_controller.client.create_label.side_effect = lambda label_group_id, name: ct_label_factory(
        id=next(label_id_iter), group_id=label_group_id, name=name, created_at=msk_now, updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.create_label_group.assert_called_once_with(name='new group')
    assert sync_controller.client.create_label.call_args_list == [
        call(label_group_id=2, name='new label 1'),
        call(label_group_id=2, name='new label 2'),
        call(label_group_id=2, name='new label 3'),
    ]
    new_group.refresh_from_db()
    assert_fields(new_group, tb_id=2, created_at=msk_now, updated_at=msk_now)
    assert_fields(
        Label.objects.filter(id__in=new_label_ids).order_by('tb_id'),
        dict(tb_id=21, name='new label 1'),
        dict(tb_id=22, name='new label 2'),
        dict(tb_id=23, name='new label 3'),
        created_at=msk_now, updated_at=msk_now,
    )
    assert Label.objects.filter(group__tb_id=1).count() == 3
    sync_controller.client.delete_label_group.assert_not_called()
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.delete_label.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()


def test_create_label(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    group = label_group_factory(name='test group', tb_id=1)
    label_factory(group=group, name='deleted label', tb_id=8888, tb_deleted=True)
    label_factory(group=group, name='label 1', tb_id=11)
    label_factory(group=group, name='label 2', tb_id=None, created_at=None, updated_at=None)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='test group', labels=(
        ct_label_factory(id=11, name='label 1'),
    ))]
    label_id_iter = iter(range(12, 100))
    sync_controller.client.create_label.side_effect = lambda label_group_id, name: ct_label_factory(
        id=next(label_id_iter), group_id=label_group_id, name=name, created_at=msk_now, updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.create_label_group.assert_not_called()
    sync_controller.client.create_label.assert_called_once_with(label_group_id=1, name='label 2')
    assert_fields(
        group.labels.order_by('tb_id').filter(tb_deleted=False),
        dict(tb_id=11, name='label 1'),
        dict(tb_id=12, name='label 2', created_at=msk_now, updated_at=msk_now),
    )
    sync_controller.client.delete_label_group.assert_not_called()
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.delete_label.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()


def test_delete_group(sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory):
    group = label_group_factory(name='test group', tb_id=1)
    for idx in range(1, 3):
        label_factory(group=group, name=f'test label {idx}', tb_id=10 + idx)
    sync_controller.client.get_label_groups.return_value = [
        ct_label_group_factory(id=1, name='test group', labels=(
            ct_label_factory(id=11, name='test label 1'),
            ct_label_factory(id=12, name='test label 2'),
        )),
        ct_label_group_factory(id=2, name='deleted group', labels=(
            ct_label_factory(id=21, name='deleted label 1'),
            ct_label_factory(id=22, name='deleted label 2'),
        )),
    ]

    sync_controller.sync()

    sync_controller.client.delete_label_group.assert_called_once_with(2)
    sync_controller.client.delete_label.assert_not_called()
    assert values_list(Label.objects.all(), 'tb_id') == [11, 12]
    sync_controller.client.create_label_group.assert_not_called()
    sync_controller.client.create_label.assert_not_called()
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()


def test_delete_label(sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory):
    group = label_group_factory(name='test group', tb_id=1)
    for idx in range(2, 4):
        label_factory(group=group, name=f'test label {idx}', tb_id=10 + idx)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='test group', labels=(
        ct_label_factory(id=11, name='test label 1'),
        ct_label_factory(id=12, name='test label 2'),
        ct_label_factory(id=13, name='test label 3'),
    ))]

    sync_controller.sync()

    sync_controller.client.delete_label.assert_called_once_with(11)
    sync_controller.client.delete_label_group.assert_not_called()
    assert values_list(Label.objects.all(), 'tb_id') == [12, 13]
    sync_controller.client.create_label_group.assert_not_called()
    sync_controller.client.create_label.assert_not_called()
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()


def test_rename_group(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    group = label_group_factory(name='new name', tb_id=1)
    label_factory(group=group, name='label 1', tb_id=11)
    label_factory(group=group, name='label 2', tb_id=12)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='old name', labels=(
        ct_label_factory(id=11, name='label 1'), ct_label_factory(id=12, name='label 2')))]
    sync_controller.client.rename_label_group.return_value = ct_label_group_factory(id=1, name='new name', labels=(
        ct_label_factory(id=11, name='label 1'), ct_label_factory(id=12, name='label 2')), updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.rename_label_group.assert_called_once_with(label_group_id=1, name='new name')
    sync_controller.client.rename_label.assert_not_called()
    group.refresh_from_db()
    assert_fields(group, name='new name', updated_at=msk_now)
    sync_controller.client.create_label_group.assert_not_called()
    sync_controller.client.create_label.assert_not_called()
    sync_controller.client.delete_label_group.assert_not_called()
    sync_controller.client.delete_label.assert_not_called()


def test_rename_label(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    group = label_group_factory(name='test group', tb_id=1)
    label_factory(group=group, name='label 1', tb_id=11)
    label_factory(group=group, name='label 2 new name', tb_id=12)
    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='test group', labels=(
        ct_label_factory(id=11, name='label 1'), ct_label_factory(id=12, name='label 2')))]
    sync_controller.client.rename_label.return_value = ct_label_factory(
        id=12, name='label 2 new name', updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.rename_label.assert_called_once_with(label_id=12, name='label 2 new name')
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.create_label_group.assert_not_called()
    sync_controller.client.create_label.assert_not_called()
    sync_controller.client.delete_label_group.assert_not_called()
    sync_controller.client.delete_label.assert_not_called()


def test_recreate_group(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    group_1 = label_group_factory(name='group 1', tb_id=1)
    group_2 = label_group_factory(name='group 2', tb_id=2)
    label_ids = []
    for idx in range(1, 4):
        label_ids.append(label_factory(group=group_1, name=f'label 1.{idx}', tb_id=10 + idx).id)
        label_factory(group=group_2, name=f'label 2.{idx}', tb_id=20 + idx)
    sync_controller.client.get_label_groups.return_value = [
        ct_label_group_factory(id=4441, name='group 1', labels=(
            ct_label_factory(id=11, name='label 1.1'),
            ct_label_factory(id=12, name='label 1.2'),
            ct_label_factory(id=13, name='label 1.3'),
        )),
        ct_label_group_factory(id=2, name='group 2', labels=(
            ct_label_factory(id=21, name='label 2.1'),
            ct_label_factory(id=22, name='label 2.2'),
            ct_label_factory(id=23, name='label 2.3'),
        )),
    ]
    sync_controller.client.create_label_group.return_value = ct_label_group_factory(
        id=8881, name='group 1', created_at=msk_now, updated_at=msk_now)
    label_id_iter = iter((88811, 88812, 88813))
    sync_controller.client.create_label.side_effect = lambda label_group_id, name: ct_label_factory(
        id=next(label_id_iter), group_id=label_group_id, name=name, created_at=msk_now, updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.delete_label_group.assert_called_once_with(4441)
    sync_controller.client.delete_label.assert_not_called()
    sync_controller.client.create_label_group.assert_called_once_with(name='group 1')
    assert sync_controller.client.create_label.call_args_list == [
        call(label_group_id=8881, name='label 1.1'),
        call(label_group_id=8881, name='label 1.2'),
        call(label_group_id=8881, name='label 1.3'),
    ]
    group_1.refresh_from_db()
    assert_fields(group_1, tb_id=8881, created_at=msk_now, updated_at=msk_now)
    assert_fields(
        Label.objects.filter(id__in=label_ids).order_by('tb_id'),
        dict(tb_id=88811, name='label 1.1'),
        dict(tb_id=88812, name='label 1.2'),
        dict(tb_id=88813, name='label 1.3'),
        created_at=msk_now, updated_at=msk_now,
    )
    assert values_list(Label.objects.filter(group=group_2), 'tb_id') == [21, 22, 23]
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()


def test_recreate_label(
    msk_now, sync_controller, label_factory, label_group_factory, ct_label_group_factory, ct_label_factory,
):
    group = label_group_factory(name='test group', tb_id=1)
    label_factory(group=group, name='label 1', tb_id=11)
    label_factory(group=group, name='label 2', tb_id=12)

    sync_controller.client.get_label_groups.return_value = [ct_label_group_factory(id=1, name='test group', labels=(
        ct_label_factory(id=11, name='label 1'), ct_label_factory(id=44412, name='label 2')))]
    sync_controller.client.create_label.return_value = ct_label_factory(
        id=88812, group_id=1, name='label 2', created_at=msk_now, updated_at=msk_now)

    sync_controller.sync()

    sync_controller.client.delete_label.assert_called_once_with(44412)
    sync_controller.client.delete_label_group.assert_not_called()
    sync_controller.client.create_label.assert_called_once_with(label_group_id=1, name='label 2')
    sync_controller.client.create_label_group.assert_not_called()
    assert_fields(
        group.labels.order_by('tb_id'),
        dict(tb_id=11, name='label 1'),
        dict(tb_id=88812, name='label 2', created_at=msk_now, updated_at=msk_now),
    )
    sync_controller.client.rename_label_group.assert_not_called()
    sync_controller.client.rename_label.assert_not_called()
