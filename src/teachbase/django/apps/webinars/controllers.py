from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Dict, Iterable, Type

from django.db.models import QuerySet

from teachbase.django.apps.users.controllers import UserController
from teachbase.django.apps.users.models import User
from teachbase.django.controllers import (
    PK, ModelCache, ModelCacheLookupError, ModelController, SkipSync, SyncController,
)

from .models import Webinar, WebinarUserStat


if TYPE_CHECKING:
    from collections.abc import Iterator

    from teachbase.client import TeachbaseClient
    from teachbase.client import types as ct

    from teachbase.django.controllers import FieldValues


class WebinarController(ModelController[Webinar]):
    model = 'webinars.Webinar'


class WebinarSyncController(SyncController[Webinar]):
    model = 'webinars.Webinar'

    def get_collection(self) -> Iterator[ct.Webinar]:
        return self.client.get_webinars_iter()

    def get_field_values(self, ct_instance: ct.Webinar, **extra_fields) -> FieldValues:
        return {
            'name': ct_instance.name,
            'description': ct_instance.description,
            'started_at': ct_instance.started_at,
            'finished_at': ct_instance.finished_at,
        }


class WebinarUserStatController(SyncController[WebinarUserStat]):
    model = WebinarUserStat

    client: TeachbaseClient

    _users_filter_by: Dict[str, Iterable[ct.Id]] = {}
    user_controller_cls: ClassVar[Type[ModelController[User]]] = UserController
    webinar_controller_cls: ClassVar[Type[ModelController[Webinar]]] = WebinarController

    user_cache: ModelCache[User] | None = None
    webinar_cache: ModelCache[Webinar] | None = None

    def post_init(self, users: Iterable[ct.Id] | ct.Id | None = None) -> None:
        if users is None:
            self._users_filter_by = {}
        elif isinstance(users, ct.Id):
            self._users_filter_by = {'id__in': (users,)}
        elif all(isinstance(user, ct.Id) for user in users):
            self._users_filter_by = {'id__in': users}
        else:
            assert False, 'filter_by is not assigned'
        self.user_cache = self.user_controller_cls(parent=self).get_cache(**self._users_filter_by)
        self.webinar_cache = self.webinar_controller_cls(parent=self).get_cache()

    def get_collection(self) -> Iterator[ct.WebinarUserStat]:
        for webinar_tb_id in Webinar.objects.values_list('tb_id', flat=True):
            for webinar_stat_obj in self.client.get_webinar_summary_user_stats_iter(webinar_tb_id):
                yield webinar_stat_obj

    def pre_sync_instance(
        self, ct_instance: ct.WebinarUserStat, *, delete: bool = True, **extra_fields: Any,
    ) -> FieldValues | None:
        try:
            return {
                'user': self.user_cache[ct_instance.id],
                'webinar': self.webinar_cache[ct_instance.webinar_id],
            }
        except ModelCacheLookupError as exc:
            # Существуют записи, ссылающиеся на несуществующих пользователей (возможно и на несуществующие потоки)
            raise SkipSync(str(exc))

    def prepare_get_kwargs(self, ct_instance: WebinarUserStat | ct.Id) -> dict[str, Any]:
        return {'webinar': self.webinar_cache[ct_instance.webinar_id], 'user__tb_id': ct_instance.id}

    def get_field_values(self, ct_instance: ct.WebinarUserStat, **extra_fields) -> FieldValues:
        return {
            'webinar': extra_fields.get('webinar'),
            'user': extra_fields.get('user'),
            'joined_at': ct_instance.joined_at,
            'leaved_at': ct_instance.leaved_at,
            'time_spent': ct_instance.time_spent,
            'attended': ct_instance.attended,
        }

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[WebinarUserStat]:
        to_delete_qs = super().get_queryset_for_delete(exclude_ids=exclude_ids)
        if self._users_filter_by:
            return to_delete_qs.filter(user_id__in=self._users_filter_by.get('id__in'))
        return to_delete_qs
