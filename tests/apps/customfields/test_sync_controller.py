import pytest

from teachbase.client import types as ct

from teachbase.django.apps.customfields.controllers import CustomFieldSyncController
from teachbase.django.apps.customfields.models import CustomField

from tests.testlib import assert_fields, stariter


pytestmark = pytest.mark.django_db


@pytest.fixture
def sync_controller(teachbase_client):
    return CustomFieldSyncController(client=teachbase_client)


def test_create_update(sync_controller, custom_field_factory, ct_custom_field_factory):
    old_field = custom_field_factory(
        tb_id=1, name='old field', type=CustomField.Type.NUMBER, position=1, visible=True, editable=True)
    sync_controller.client.get_custom_fields_iter.return_value = stariter(
        ct_custom_field_factory(
            id=1, name='new name', type=ct.CustomField.Type.NUMBER, position=2, visible=True, editable=True),
        ct_custom_field_factory(
            id=2, name='new field', type=ct.CustomField.Type.STRING, position=1, visible=True, editable=False),
    )

    sync_controller.sync()

    assert CustomField.objects.count() == 2
    assert_fields(
        CustomField.objects.get(tb_id=2),
        name='new field', type=CustomField.Type.STRING, position=1, visible=True, editable=False,
    )
    old_field.refresh_from_db()
    assert_fields(
        old_field, tb_id=1, name='new name', type=CustomField.Type.NUMBER, position=2, visible=True, editable=True)


def test_delete(sync_controller, custom_field_factory, ct_custom_field_factory):
    field_1 = custom_field_factory(tb_id=1)
    field_2 = custom_field_factory(tb_id=2)
    sync_controller.client.get_custom_fields_iter.return_value = stariter(ct_custom_field_factory(id=2))

    sync_controller.sync()

    assert CustomField.objects.count() == 2
    field_1.refresh_from_db()
    assert field_1.tb_deleted
    field_2.refresh_from_db()
    assert not field_2.tb_deleted


def test_restore(sync_controller, custom_field_factory, ct_custom_field_factory):
    field_1 = custom_field_factory(tb_id=1, tb_deleted=True)
    field_2 = custom_field_factory(tb_id=2)
    sync_controller.client.get_custom_fields_iter.return_value = stariter(
        ct_custom_field_factory(id=1), ct_custom_field_factory(id=2))

    sync_controller.sync()

    assert CustomField.objects.count() == 2
    field_1.refresh_from_db()
    assert not field_1.tb_deleted
    field_2.refresh_from_db()
    assert not field_2.tb_deleted
