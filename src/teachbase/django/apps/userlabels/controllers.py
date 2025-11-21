from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Type

from teachbase.client import types as ct

from teachbase.django.apps.labels.controllers import LabelController
from teachbase.django.controllers import ModelCacheLookupError, SkipSync, SyncController

from .models import UserLabel


if TYPE_CHECKING:
    from django.db.models import QuerySet

    from teachbase.django.apps.labels.models import Label
    from teachbase.django.apps.users.models import User
    from teachbase.django.controllers import PK, FieldValues, ModelCache, ModelController


class UserLabelSyncController(SyncController[UserLabel]):
    model = 'userlabels.UserLabel'

    label_controller_cls: ClassVar[Type[ModelController[Label]]] = LabelController

    def post_init(self, *, user: User, label_cache: ModelCache[Label] | None = None) -> None:
        self.user = user
        if label_cache is None:
            label_cache = self.label_controller_cls(parent=self).get_cache()
        self.label_cache = label_cache

    def get_collection(self) -> list[ct.Label]:
        return self.client.get_user_labels(self.user.tb_id)

    def prepare_get_kwargs(self, ct_instance: ct.Label | ct.Id) -> dict[str, Any]:
        if isinstance(ct_instance, ct.Id):
            tb_id = ct_instance
        else:
            tb_id = ct_instance.id
        return {'label__tb_id': tb_id, 'user': self.user}

    def get_field_values(self, ct_instance: ct.Label, **extra_fields: Any) -> FieldValues:
        try:
            label = self.label_cache[ct_instance.id]
        except ModelCacheLookupError:
            raise SkipSync('label not found; sync label groups/labels first')
        return {
            'user': self.user,
            'label': label,
        }

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[UserLabel]:
        return super().get_queryset_for_delete(exclude_ids=exclude_ids).filter(user=self.user)
