from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Type

from teachbase.django.controllers import ModelController, PruneController, ReverseSyncController, SyncController

from .models import Label, LabelGroup


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.client import types as ct

    from teachbase.django.controllers import PK, FieldValues


class LabelController(ModelController[Label]):
    model = 'labels.Label'


class LabelSyncController(SyncController[Label]):
    model = 'labels.Label'

    def post_init(self, *, label_group: LabelGroup, ct_label_group: ct.LabelGroup | None = None) -> None:
        self.label_group = label_group
        self.ct_label_group = ct_label_group

    def get_collection(self) -> tuple[ct.Label]:
        assert self.ct_label_group is not None
        return self.ct_label_group.labels

    def get_field_values(self, ct_instance: ct.Label) -> FieldValues:
        return {
            'name': ct_instance.name,
            'group': self.label_group,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
        }

    def prepare_get_kwargs(self, ct_instance: ct.Label | ct.Id) -> dict[str, Any]:
        kwargs = super().prepare_get_kwargs(ct_instance)
        kwargs['group'] = self.label_group
        return kwargs

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[Label]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(group=self.label_group)


class LabelPruneController(PruneController[Label]):
    model = 'labels.Label'

    def get_queryset_for_prune(self) -> QuerySet[Label]:
        return self.model_cls.objects.filter(group__tb_deleted=True)


class LabelGroupSyncController(SyncController[LabelGroup]):
    model = 'labels.LabelGroup'

    label_sync_controller_cls: ClassVar[Type[SyncController]] = LabelSyncController
    label_prune_controller_cls: ClassVar[Type[PruneController]] = LabelPruneController

    def post_init(self, sync_labels: bool = True):
        self.sync_labels = sync_labels

    def get_collection(self) -> list[ct.LabelGroup]:
        return self.client.get_label_groups()

    def get_field_values(self, ct_instance: ct.LabelGroup) -> FieldValues:
        return {
            'name': ct_instance.name,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
        }

    def post_sync_instance(
        self, ct_instance: ct.LabelGroup, instance: LabelGroup, *args, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_labels:
            self.label_sync_controller_cls(
                self.client, parent=self, label_group=instance, ct_label_group=ct_instance).sync(delete=delete)

    def post_sync_collection(self, *args, delete: bool = True, **kwargs) -> None:
        if delete and self.sync_labels:
            self.label_prune_controller_cls(parent=self).prune()


class LabelReverseSyncController(ReverseSyncController[Label]):
    model = 'labels.Label'

    label_sync_controller_cls: ClassVar[Type[SyncController]] = LabelSyncController

    def is_instance_synced(self, instance: Label, ct_instance: ct.Label) -> bool:
        return instance.name == ct_instance.name

    def update_in_teachbase(self, instance: Label) -> None:
        ct_instance = self.client.rename_label(label_id=instance.tb_id, name=instance.name)
        self.label_sync_controller_cls(
            client=self.client, parent=self, label_group=instance.group).sync_instance(ct_instance, instance)

    def create_in_teachbase(self, instance: Label) -> None:
        ct_instance = self.client.create_label(label_group_id=instance.group.tb_id, name=instance.name)
        self.label_sync_controller_cls(
            client=self.client, parent=self, label_group=instance.group).sync_instance(ct_instance, instance)

    def delete_from_teachbase(self, ct_instance: ct.Label) -> None:
        self.client.delete_label(ct_instance.id)


class LabelGroupReverseSyncController(ReverseSyncController[LabelGroup]):
    model = 'labels.LabelGroup'

    label_group_sync_controller_cls: ClassVar[Type[SyncController]] = LabelGroupSyncController
    label_reverse_sync_controller_cls: ClassVar[Type[ReverseSyncController]] = LabelReverseSyncController

    def post_init(self):
        self.label_group_sync_controller = self.label_group_sync_controller_cls(
            client=self.client, parent=self, sync_labels=False)
        self.label_reverse_sync_controller = self.label_reverse_sync_controller_cls(client=self.client, parent=self)

    def get_teachbase_collection(self) -> list[ct.LabelGroup]:
        return self.client.get_label_groups()

    def is_instance_synced(self, instance: LabelGroup, ct_instance: ct.LabelGroup) -> bool:
        return instance.name == ct_instance.name

    def post_sync_instance(self, instance: LabelGroup, ct_instance: ct.LabelGroup) -> None:
        labels = instance.labels.filter(tb_deleted=False)
        ct_labels = ct_instance.labels
        self.label_reverse_sync_controller.sync_collection(labels, ct_labels)

    def update_in_teachbase(self, instance: LabelGroup) -> None:
        ct_instance = self.client.rename_label_group(label_group_id=instance.tb_id, name=instance.name)
        self.label_group_sync_controller.sync_instance(ct_instance, instance)

    def create_in_teachbase(self, instance: LabelGroup) -> None:
        ct_instance = self.client.create_label_group(name=instance.name)
        self.label_group_sync_controller.sync_instance(ct_instance, instance)
        self.label_reverse_sync_controller.batch_create_in_teachbase(instance.labels.filter(tb_deleted=False))

    def delete_from_teachbase(self, ct_instance: ct.LabelGroup) -> None:
        self.client.delete_label_group(ct_instance.id)
