from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Iterator, Type

from teachbase.client import types as ct

from teachbase.django.apps.customfields.controllers import CustomFieldController
from teachbase.django.controllers import ModelCacheLookupError, SkipSync, SyncController

from .models import UserCustomField


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.django.apps.customfields.models import CustomField
    from teachbase.django.apps.users.models import User
    from teachbase.django.controllers import PK, FieldValues, ModelCache, ModelController


class UserCustomFieldSyncController(SyncController[UserCustomField]):
    model = 'usercustomfields.UserCustomField'

    custom_field_controller_cls: ClassVar[Type[ModelController[CustomField]]] = CustomFieldController

    def post_init(self, *, user: User, custom_field_cache: ModelCache[CustomField] | None = None) -> None:
        self.user = user
        if custom_field_cache is None:
            custom_field_cache = self.custom_field_controller_cls(parent=self).get_cache()
        self.custom_field_cache = custom_field_cache

    def get_collection(self) -> Iterator[ct.UserFieldValue]:
        return self.client.get_user_field_values_iter(self.user.tb_id)

    def prepare_get_kwargs(self, ct_instance: ct.UserFieldValue | ct.Id) -> dict[str, Any]:
        if isinstance(ct_instance, ct.Id):
            raise TypeError('Id is not supported, use UserFieldValue')
        return {'custom_field__tb_id': ct_instance.custom_field_id, 'user': self.user}

    def get_field_values(self, ct_instance: ct.UserFieldValue, **extra_fields: Any) -> FieldValues:
        try:
            custom_field = self.custom_field_cache[ct_instance.custom_field_id]
        except ModelCacheLookupError:
            raise SkipSync('custom field not found; sync custom fields first')
        return {
            'user': self.user,
            'custom_field': custom_field,
            'raw_value': ct_instance.value,
        }

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[UserCustomField]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(user=self.user)
