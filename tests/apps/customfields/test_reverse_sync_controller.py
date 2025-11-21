import pytest

from teachbase.client import types as ct

from teachbase.django.apps.customfields.controllers import CustomFieldReverseSyncController
from teachbase.django.apps.customfields.models import CustomField

from tests.testlib import assert_fields, stariter


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return CustomFieldReverseSyncController(client=teachbase_client)


def test_create(sync_controller, custom_field_factory, ct_custom_field_factory):
    deleted = custom_field_factory(name='deleted', tb_id=3333, tb_deleted=True)
    old = custom_field_factory(
        name='old', tb_id=1, position=1, type=CustomField.Type.STRING, visible=True, editable=True)
    new = custom_field_factory(
        name='new', tb_id=None, position=2, type=CustomField.Type.NUMBER, visible=True, editable=False)
    ct_old = ct_custom_field_factory(
        name='old', id=1, position=1, type=ct.CustomField.Type.STRING, visible=True, editable=True)
    ct_new = ct_custom_field_factory(
        name='new', id=2, position=2, type=ct.CustomField.Type.NUMBER, visible=True, editable=False)
    sync_controller.client.create_custom_field.return_value = ct_new
    sync_controller.client.get_custom_fields_iter.side_effect = (stariter(ct_old), stariter(ct_old, ct_new))

    sync_controller.sync()

    assert CustomField.objects.count() == 3
    old.refresh_from_db()
    new.refresh_from_db()
    assert_fields(
        [old, new],
        dict(name='old', tb_id=1, position=1, type=CustomField.Type.STRING, visible=True, editable=True),
        dict(name='new', tb_id=2, position=2, type=CustomField.Type.NUMBER, visible=True, editable=False),
        tb_deleted=False,
    )
    deleted.refresh_from_db()
    assert deleted.tb_deleted
    assert sync_controller.client.get_custom_fields_iter.call_count == 2
    sync_controller.client.create_custom_field.assert_called_once_with(
        name='new', type=ct.CustomField.Type.NUMBER, position=2, visible=True, editable=False)
    sync_controller.client.update_custom_field.assert_not_called()
    sync_controller.client.delete_custom_field.assert_not_called()


def test_delete(sync_controller, custom_field_factory, ct_custom_field_factory):
    field = custom_field_factory(
        name='field', tb_id=1, position=1, type=CustomField.Type.STRING, visible=True, editable=True)
    ct_field = ct_custom_field_factory(
        name='field', id=1, position=1, type=ct.CustomField.Type.STRING, visible=True, editable=True)
    ct_deleted_field = ct_custom_field_factory(
        name='deleted', id=2, position=2, type=ct.CustomField.Type.NUMBER, visible=True, editable=False)
    sync_controller.client.get_custom_fields_iter.side_effect = (
        stariter(ct_field, ct_deleted_field), stariter(ct_field))

    sync_controller.sync()

    assert CustomField.objects.count() == 1
    field.refresh_from_db()
    assert_fields(
        field,
        name='field', tb_id=1, position=1, type=CustomField.Type.STRING, visible=True, editable=True, tb_deleted=False,
    )
    assert sync_controller.client.get_custom_fields_iter.call_count == 2
    sync_controller.client.create_custom_field.assert_not_called()
    sync_controller.client.update_custom_field.assert_not_called()
    sync_controller.client.delete_custom_field.assert_called_once_with(ct_deleted_field)


def test_update(sync_controller, custom_field_factory, ct_custom_field_factory):
    field_1 = custom_field_factory(
        name='field 1', tb_id=1, position=1, type=CustomField.Type.DATE, visible=True, editable=True)
    field_2 = custom_field_factory(
        name='field 2 updated', tb_id=2, position=3, type=CustomField.Type.NUMBER, visible=True, editable=False)
    ct_field_1 = ct_custom_field_factory(
        name='field 1', id=1, position=1, type=ct.CustomField.Type.DATE, visible=True, editable=True)
    ct_field_2 = ct_custom_field_factory(
        name='field 2 updated', id=2, position=3, type=ct.CustomField.Type.NUMBER, visible=True, editable=False)
    ct_field_2_outdated = ct_custom_field_factory(
        name='field 2', id=2, position=2, type=ct.CustomField.Type.STRING, visible=False, editable=True)
    sync_controller.client.get_custom_fields_iter.side_effect = (
        stariter(ct_field_1, ct_field_2_outdated), stariter(ct_field_1, ct_field_2))
    sync_controller.client.update_custom_field.return_value = ct_field_2

    sync_controller.sync()

    sync_controller.client.create_custom_field.assert_not_called()
    sync_controller.client.update_custom_field.assert_called_once_with(
        custom_field_id=2, name='field 2 updated', position=3, type=ct.CustomField.Type.NUMBER,
        visible=True, editable=False,
    )
    sync_controller.client.delete_custom_field.assert_not_called()
    assert_fields(
        CustomField.objects.order_by('tb_id'),
        dict(id=field_1.id, tb_id=1, position=1, type=CustomField.Type.DATE, visible=True, editable=True),
        dict(id=field_2.id, tb_id=2, position=3, type=CustomField.Type.NUMBER, visible=True, editable=False),
        tb_deleted=False,
    )


def test_recreate(sync_controller, custom_field_factory, ct_custom_field_factory):
    field_1 = custom_field_factory(
        name='field 1', tb_id=1, position=1, type=CustomField.Type.DATE, visible=True, editable=True)
    field_2 = custom_field_factory(
        name='field 2', tb_id=2, position=2, type=CustomField.Type.NUMBER, visible=True, editable=False)
    ct_field_1 = ct_custom_field_factory(
        name='field 1', id=1, position=1, type=ct.CustomField.Type.DATE, visible=True, editable=True)
    ct_field_2 = ct_custom_field_factory(
        name='field 2', id=4442, position=2, type=ct.CustomField.Type.NUMBER, visible=True, editable=False)
    ct_field_2_recreated = ct_custom_field_factory(
        name='field 2', id=8882, position=2, type=ct.CustomField.Type.NUMBER, visible=True, editable=False)
    sync_controller.client.get_custom_fields_iter.side_effect = (
        stariter(ct_field_1, ct_field_2), stariter(ct_field_1, ct_field_2_recreated))
    sync_controller.client.create_custom_field.return_value = ct_field_2_recreated

    sync_controller.sync()

    sync_controller.client.create_custom_field.assert_called_once_with(
        name='field 2', type=ct.CustomField.Type.NUMBER, position=2, visible=True, editable=False)
    sync_controller.client.update_custom_field.assert_not_called()
    sync_controller.client.delete_custom_field.assert_called_once_with(ct_field_2)
    assert_fields(
        CustomField.objects.order_by('tb_id'),
        dict(id=field_1.id, tb_id=1, position=1, type=CustomField.Type.DATE, visible=True, editable=True),
        dict(id=field_2.id, tb_id=8882, position=2, type=CustomField.Type.NUMBER, visible=True, editable=False),
        tb_deleted=False,
    )
