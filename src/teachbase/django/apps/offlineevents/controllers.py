from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Iterable, Type

from teachbase.client import types as ct

from teachbase.django.apps.offlineevents.models import OfflineEvent
from teachbase.django.apps.users.controllers import UserController
from teachbase.django.apps.users.models import User
from teachbase.django.controllers import ModelCacheLookupError, ModelController, SkipSync, SyncController


if TYPE_CHECKING:
    from teachbase.django.controllers import FieldValues, ModelCache


class OfflineEventController(ModelController[OfflineEvent]):
    model = 'offlineevents.OfflineEvent'


class OfflineEventSyncController(SyncController[OfflineEvent]):
    user_controller_cls: ClassVar[Type[ModelController[User]]] = UserController
    user_cache: ModelCache[User] | None = None

    model = 'offlineevents.OfflineEvent'

    def post_init(self):
        self.user_cache = self.user_controller_cls(parent=self).get_cache()

    def pre_sync_instance(
        self, ct_instance: ct.Model, *, delete: bool = True, **extra_fields: Any,
    ) -> FieldValues | None:
        try:
            return {
                'owner': self.user_cache[ct_instance.owner_id],
            }
        except ModelCacheLookupError as exc:
            # Существуют записи, ссылающиеся на несуществующих пользователей (возможно и на несуществующие потоки)
            raise SkipSync(str(exc))

    def get_collection(self) -> Iterable[ct.OfflineEvent]:
        return self.client.get_offline_events_iter()

    def get_field_values(self, ct_instance: ct.OfflineEvent, owner: User) -> FieldValues:
        return {
            'owner': owner,
            'name': ct_instance.name,
            'description': ct_instance.description,
            'started_at': ct_instance.started_at,
            'finished_at': ct_instance.finished_at,
            'participants_count': ct_instance.participants_count,
            'max_score': ct_instance.max_score,
            'external_link': ct_instance.external_link,
            'finished': ct_instance.finished,
            'updated_at': ct_instance.updated_at,
            'created_at': ct_instance.created_at,
        }


class OfflineEventStatSyncController(SyncController[OfflineEvent]):
    model = 'offlineevents.OfflineEventStat'
    user_controller_cls: ClassVar[Type[ModelController[User]]] = UserController
    event_controller_cls: ClassVar[Type[ModelController[OfflineEvent]]] = OfflineEventController

    user_cache: ModelCache[User] | None = None
    event_cache: ModelCache[OfflineEvent] | None = None

    def get_collection(self) -> Iterable[ct.OfflineEventStat]:
        return self.client.get_offline_events_stats_iter()

    def post_init(self, **kwargs):
        self.user_cache = self.user_controller_cls(parent=self).get_cache()
        self.event_cache = self.event_controller_cls(parent=self).get_cache()

    def pre_sync_instance(
        self, ct_instance: ct.Model, *, delete: bool = True, **extra_fields: Any,
    ) -> FieldValues | None:
        try:
            return {
                'user': self.user_cache[ct_instance.user_id],
                'event': self.event_cache[ct_instance.event_id]
            }
        except ModelCacheLookupError as exc:
            # Существуют записи, ссылающиеся на несуществующих пользователей (возможно и на несуществующие потоки)
            raise SkipSync(str(exc))

    def get_field_values(
        self, ct_instance: ct.OfflineEventStat,
        user: User, event: OfflineEvent
    ) -> FieldValues:
        return {
            'user': user,
            'event': event,
            'late': ct_instance.late,
            'attended': ct_instance.attended,
            'score': ct_instance.score,
            'comment': ct_instance.comment,
            'updated_at': ct_instance.updated_at,
            'created_at': ct_instance.created_at,
        }
