from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar, Iterable, Iterator, Type

from teachbase.django.controllers import ModelController, ReverseSyncController, SyncController

from .models import CustomField


if TYPE_CHECKING:
    from teachbase.client import types as ct

    from teachbase.django.controllers import FieldValues


class CustomFieldController(ModelController[CustomField]):
    model = 'customfields.CustomField'


class CustomFieldSyncController(SyncController[CustomField]):
    model = 'customfields.CustomField'

    def get_collection(self) -> Iterator[ct.CustomField]:
        return self.client.get_custom_fields_iter()

    def get_field_values(self, ct_instance: ct.CustomField) -> FieldValues:
        return {
            'name': ct_instance.name,
            'type': ct_instance.type,
            'position': ct_instance.position,
            'visible': ct_instance.visible,
            'editable': ct_instance.editable,
        }


class CustomFieldReverseSyncController(ReverseSyncController[CustomField]):
    model = 'customfields.CustomField'

    custom_field_sync_controller_cls: ClassVar[Type[SyncController]] = CustomFieldSyncController

    def post_init(self):
        self.custom_field_sync_controller = self.custom_field_sync_controller_cls(client=self.client, parent=self)

    def get_teachbase_collection(self) -> Iterator[ct.CustomField]:
        return self.client.get_custom_fields_iter()

    def _extract_fields(self, instance: CustomField) -> FieldValues:
        return {
            'name': instance.name,
            'type': CustomField.Type.reverse_map(instance.type),
            'position': instance.position,
            'visible': instance.visible,
            'editable': instance.editable,
        }

    def is_instance_synced(self, instance: CustomField, ct_instance: ct.CustomField) -> bool:
        for field, value in self._extract_fields(instance).items():
            if value != getattr(ct_instance, field):
                return False
        return True

    def create_in_teachbase(self, instance: CustomField) -> None:
        ct_instance = self.client.create_custom_field(**self._extract_fields(instance))
        self.custom_field_sync_controller.sync_instance(ct_instance, instance)

    def update_in_teachbase(self, instance: CustomField) -> None:
        ct_instance = self.client.update_custom_field(custom_field_id=instance.tb_id, **self._extract_fields(instance))
        self.custom_field_sync_controller.sync_instance(ct_instance, instance)

    def delete_from_teachbase(self, ct_instance: ct.CustomField) -> None:
        self.client.delete_custom_field(ct_instance)

    def post_sync_collection(self, instances: Iterable[CustomField], ct_instances: Iterable[ct.CustomField]) -> None:
        # Необходимо ещё раз синхронизировать все объекты, т.к. API методы создания/обновления возвращают объекты
        # с теми же position, что были переданы, без исправлений дублей.
        self.custom_field_sync_controller.sync()
