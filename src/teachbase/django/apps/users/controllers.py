from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar, Iterable, Type

from django.conf import settings

from teachbase.client import types as ct

from teachbase.django.apps.customfields.controllers import CustomFieldController
from teachbase.django.apps.labels.controllers import LabelController
from teachbase.django.apps.usercustomfields.controllers import UserCustomFieldSyncController
from teachbase.django.apps.userlabels.controllers import UserLabelSyncController
from teachbase.django.controllers import ModelController, SyncController

from .models import User


if TYPE_CHECKING:
    from teachbase.django.apps.customfields.models import CustomField
    from teachbase.django.apps.labels.models import Label
    from teachbase.django.apps.usercustomfields.models import UserCustomField
    from teachbase.django.apps.userlabels.models import UserLabel
    from teachbase.django.controllers import FieldValues, ModelCache


class UserController(ModelController[User]):
    model = settings.AUTH_USER_MODEL


class UserSyncController(SyncController[User]):
    model = settings.AUTH_USER_MODEL

    label_controller_cls: ClassVar[Type[ModelController[Label]]] = LabelController
    user_label_sync_contoller_cls: ClassVar[Type[SyncController[UserLabel]]] = UserLabelSyncController

    custom_field_controller_cls: ClassVar[Type[ModelController[CustomField]]] = CustomFieldController
    user_custom_field_sync_contoller_cls: ClassVar[Type[SyncController[UserCustomField]]] = (
        UserCustomFieldSyncController)

    sync_user_labels: bool
    label_cache: ModelCache[Label] | None = None

    sync_user_custom_fields: bool
    custom_field_cache: ModelCache[CustomField] | None = None

    def post_init(self, *, sync_user_labels: bool | None = None, sync_user_custom_fields: bool | None = None) -> None:
        if sync_user_labels is None:
            sync_user_labels = self.user_label_sync_contoller_cls.initialized
        self.sync_user_labels = sync_user_labels
        if sync_user_labels:
            self.label_cache = self.label_controller_cls(parent=self).get_cache()

        if sync_user_custom_fields is None:
            sync_user_custom_fields = self.user_custom_field_sync_contoller_cls.initialized
        self.sync_user_custom_fields = sync_user_custom_fields
        if sync_user_custom_fields:
            self.custom_field_cache = self.custom_field_controller_cls(parent=self).get_cache()

    def is_instance_synced(self, src: ct.User, dest: User) -> bool:
        # При (раз)блокировке пользователя created_at не обновляется.
        return False

    def get_collection(self) -> Iterable[ct.User]:
        return self.client.get_users_iter()

    def get_field_values(self, ct_instance: ct.User) -> FieldValues:
        email = ct_instance.email or ''
        phone = ct_instance.phone or ''
        return {
            'first_name': ct_instance.first_name or '',
            'last_name': ct_instance.last_name or '',
            'username': email or phone,
            'email': email,
            'phone': phone,
            'role_id': ct_instance.role_id,
            'is_active': ct_instance.is_active and not ct_instance.is_locked,
            'created_at': ct_instance.created_at,
            'updated_at': ct_instance.updated_at,
        }

    def post_sync_instance(
        self, ct_instance: ct.User, instance: User, created: bool, *, delete: bool = True, **kwargs,
    ) -> None:
        if self.sync_user_labels:
            assert ct_instance.labels is not ct.NODATA
            self.user_label_sync_contoller_cls(
                self.client, parent=self, user=instance, label_cache=self.label_cache,
            ).sync_collection(ct_instance.labels, delete=delete)
        if self.sync_user_custom_fields:
            self.user_custom_field_sync_contoller_cls(
                self.client, parent=self, user=instance, custom_field_cache=self.custom_field_cache,
            ).sync(delete=delete)
