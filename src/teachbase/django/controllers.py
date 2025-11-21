from __future__ import annotations

import datetime
import enum
import logging
import uuid
from typing import TYPE_CHECKING, Any, Callable, ClassVar, Dict, Generic, Iterable, Sequence, Type, TypeVar

from django.apps import apps
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, ObjectDoesNotExist
from django.core.files import File
from django.db import models
from django.utils.module_loading import import_string

from teachbase.client import types as ct
from teachbase.client.exceptions import AlreadyRegistered, NotFound, TeachbaseError

from teachbase.django.models import MappedChoices


if TYPE_CHECKING:
    from django.db.models import QuerySet
    from django.db.models.fields.files import FieldFile

    from teachbase.client import TeachbaseClient


TB_ID_FIELD_NAME = 'tb_id'
TB_DELETED_FIELD_NAME = 'tb_deleted'
TB_METADATA_FIELD_NAME = 'tb_metadata'


PK = int  # TypeAlias
FieldValues = Dict[str, Any]


class TeachbaseMetadata:

    def __init__(self, instance: models.Model) -> None:
        self._instance = instance
        metadata: dict = getattr(instance, TB_METADATA_FIELD_NAME)
        self._metadata = {
            'instance': metadata.get('instance', {}),
            'fields': metadata.get('fields', {}),
        }

    @property
    def value(self) -> dict:
        return self._metadata

    @property
    def instance(self) -> dict:
        return self._metadata['instance']

    @property
    def fields(self) -> dict:
        return self._metadata['fields']

    def field(self, name: str) -> dict:
        return self.fields.setdefault(name, {})

    def set_instance_metadata(self) -> None:
        setattr(self._instance, TB_METADATA_FIELD_NAME, self._metadata)

    def save_instance(self, *, using=None) -> None:
        self._instance.save(using=using, update_fields=[TB_METADATA_FIELD_NAME])


_M = TypeVar('_M', bound=models.Model)


class ModelCacheLookupError(LookupError):

    def __init__(self, model: Type[models.Model], key_fields: tuple[str], key: tuple[Any]) -> None:
        self._model = model
        self._key_fields = key_fields
        self._key = key

    def __str__(self) -> str:
        key_repr = ', '.join(f'{field}={value}' for field, value in zip(self._key_fields, self._key))
        return f'{self._model}({key_repr}) not found'


class ModelCache(Generic[_M]):

    def __init__(
        self, model_controller: ModelController[_M], key_fields: str | Iterable[str] | None = None,
        include_deleted: bool = False, **filters: Any,
    ) -> None:
        if key_fields is None:
            key_fields = (TB_ID_FIELD_NAME,)
        elif isinstance(key_fields, str):
            key_fields = (key_fields,)
        else:
            key_fields = tuple(key_fields)
        self._key_fields = key_fields
        self._cache = {}
        self._model = model_controller.model_cls
        self._qs = model_controller.get_queryset(include_deleted=include_deleted).filter(**filters)

    def __getitem__(self, key) -> _M:
        if not isinstance(key, (list, tuple)):
            key = (key,)
        else:
            key = tuple(key)
        assert len(self._key_fields) == len(key)
        try:
            return self._cache[key]
        except KeyError:
            pass
        try:
            obj = self._qs.get(**dict(zip(self._key_fields, key)))
        except ObjectDoesNotExist:
            raise ModelCacheLookupError(self._model, self._key_fields, key)
        self._cache[key] = obj
        return obj


class ModelController(Generic[_M]):
    """Базовый класс контроллеров для работы с моделями."""

    model: ClassVar[Type[_M] | str | None]

    model_cls: ClassVar[Type[_M]]
    model_name: ClassVar[str]
    initialized: ClassVar[bool] = False
    log: ClassVar[logging.Logger]

    parent: ModelController | None

    _has_tb_id: ClassVar[bool] = False
    _has_tb_deleted: ClassVar[bool] = False

    def __new__(cls, *args, **kwargs) -> ModelController:
        if not cls.initialized:
            raise ImproperlyConfigured(f'{cls!r}: {cls.model} is not installed')
        return super().__new__(cls)

    def __init__(self, *, parent: ModelController | None = None, **kwargs: Any) -> None:
        self.parent = parent
        self.post_init(**kwargs)

    def __init_subclass__(cls) -> None:
        if 'model' not in cls.__dict__:
            return
        model_cls: str | Type[_M] | None = cls.__dict__['model']
        if model_cls is None:
            cls.initialized = False
            return
        if isinstance(model_cls, str):
            try:
                model_cls: Type[_M] = apps.get_model(model_cls)
            except LookupError:
                cls.initialized = False
                return
        cls.log = logging.getLogger(cls.__module__)
        cls.model_cls = model_cls
        cls.model_name = model_cls.__name__
        cls.initialized = True
        cls.post_class_initialized()

    @classmethod
    def post_class_initialized(cls) -> None:
        cls.inspect_model_fields()

    @classmethod
    def inspect_model_fields(cls) -> None:
        for field in cls.model_cls._meta.get_fields():
            cls.inspect_model_field(field.name, field)

    @classmethod
    def inspect_model_field(cls, name: str, field: models.Field | models.ForeignObjectRel) -> None:
        if name == TB_ID_FIELD_NAME:
            cls._has_tb_id = True
        elif name == TB_DELETED_FIELD_NAME:
            cls._has_tb_deleted = True

    def post_init(self, **kwargs: Any) -> None:
        pass

    def get_queryset(self, *, include_deleted: bool = False) -> QuerySet[_M]:
        qs = self.model_cls.objects.all()
        # Нужен ли ворнинг, если tb_deleted в модели нет, но передан include_deleted=True?
        if not include_deleted and self._has_tb_deleted:
            return qs.filter(**{TB_DELETED_FIELD_NAME: False})
        return qs

    def delete_queryset(self, queryset: QuerySet[_M]) -> None:
        if self._has_tb_deleted:
            queryset = queryset.filter(**{TB_DELETED_FIELD_NAME: False})
        id_field = TB_ID_FIELD_NAME if self._has_tb_id else 'pk'
        ids = list(queryset.values_list(id_field, flat=True))
        if not ids:
            return
        self.log.info('%s(%s=%s): deleted', self.model_name, id_field, ids)
        if self._has_tb_deleted:
            queryset.update(**{TB_DELETED_FIELD_NAME: True})
        else:
            queryset.delete()

    def delete_instance(self, instance: _M | ct.Model) -> None:
        if isinstance(instance, models.Model):
            kwargs = {'pk': instance.pk}
        elif isinstance(instance, ct.Model):
            kwargs = {TB_ID_FIELD_NAME: instance.id}
        else:
            raise TypeError(f'django.db.models.Model or teachbase.client.types.Model expected, got {instance!r}')
        self.delete_queryset(self.get_queryset().filter(**kwargs))

    def get_cache(
        self, key_fields: str | Iterable[str] | None = None, include_deleted: bool = False, **filters: Any,
    ) -> ModelCache[_M]:
        return ModelCache(model_controller=self, key_fields=key_fields, include_deleted=include_deleted, **filters)


class SkipSync(Exception):
    reason = '<no reason>'
    loglevel = logging.INFO

    def __init__(self, reason: str | None = None, *, loglevel: int | None = None):
        if reason is not None:
            self.reason = reason
        if loglevel is not None:
            self.loglevel = loglevel


class BaseSyncController(ModelController[_M]):
    """Базовый класс для контроллеров синхронизации."""

    client: TeachbaseClient

    _client: ClassVar[TeachbaseClient | Callable[..., TeachbaseClient] | None] = None
    _has_updated_at: ClassVar[bool] = False
    _file_fields: ClassVar[set[str]]
    _enum_fields: ClassVar[set[str]]

    def __init__(self, client: TeachbaseClient | None = None, **kwargs: Any) -> None:
        if client is None:
            if self._client is None:
                client: TeachbaseClient | Callable[..., TeachbaseClient] = import_string(settings.TEACHBASE_CLIENT)
                BaseSyncController._client = client
            else:
                client = self._client
            if callable(client):
                client = client()
        self.client = client
        super().__init__(**kwargs)

    @classmethod
    def post_class_initialized(cls):
        cls._file_fields = set()
        cls._enum_fields = set()
        super().post_class_initialized()

    @classmethod
    def inspect_model_field(cls, field_name: str, field: models.Field | models.ForeignObjectRel) -> None:
        super().inspect_model_field(field_name, field)
        if field_name == 'updated_at':
            cls._has_updated_at = True
        elif isinstance(field, models.FileField):
            cls._file_fields.add(field_name)
        elif getattr(field, 'choices', None):
            cls._enum_fields.add(field_name)


class SyncController(BaseSyncController[_M]):
    """Базовый класс контроллера синхронизации в «прямом» направлении.

    «Прямое» направление — из Teachbase в проект.
    """
    exclude_fields: Sequence[str] | None = None

    def get_collection(self) -> Iterable[ct.Model]:
        raise NotImplementedError

    def get_field_values(self, ct_instance: ct.Model, **extra_fields: Any) -> FieldValues:
        raise NotImplementedError

    def process_field_values(self, field_values: FieldValues) -> FieldValues:
        processed_field_values: FieldValues = {}
        for field, value in field_values.items():
            if isinstance(value, enum.Enum):
                assert field in self._enum_fields
                if not isinstance(value, MappedChoices):
                    value = MappedChoices.map(value)
                value = value.value
            processed_field_values[field] = value
        return processed_field_values

    def sync(self, *, delete: bool = True, **extra_fields: Any) -> list[PK]:
        collection = self.get_collection()
        return self.sync_collection(collection, delete=delete, **extra_fields)

    def sync_collection(self, collection: Iterable[ct.Model], *, delete: bool = True, **extra_fields: Any) -> list[PK]:
        pre_sync_extra_fields = self.pre_sync_collection(collection, delete=delete, **extra_fields)
        if pre_sync_extra_fields:
            extra_fields.update(pre_sync_extra_fields)
        instance_ids: list[PK] = []
        for ct_instance in collection:
            try:
                instance = self.sync_instance(ct_instance, delete=delete, **extra_fields)
            except Exception as maybe_exc:
                maybe_exc = self.handle_instance_sync_exception(ct_instance, maybe_exc)
                if maybe_exc is not None:
                    raise maybe_exc
            else:
                instance_ids.append(instance.pk)
        if delete:
            self.delete(exclude_ids=instance_ids)
        self.post_sync_collection(collection, delete=delete, **extra_fields)
        return instance_ids

    def handle_instance_sync_exception(self, ct_instance: ct.Model, exc: Exception) -> Exception | None:
        if isinstance(exc, SkipSync):
            self.log.log(exc.loglevel, '%s(tb_id=%s): skip: %s', self.model_name, ct_instance.id, exc.reason)
            return None
        if isinstance(exc, AlreadyRegistered):
            self.log.info(
                '%s(tb_id=%s): already registered: %s', self.model_name, ct_instance.id, exc.message)
            return None
        if isinstance(exc, NotFound):
            self.log.info('%s(tb_id=%s): not found: %s', self.model_name, ct_instance.id, exc.message)
            return None
        if isinstance(exc, TeachbaseError):
            self.log.error('%s(tb_id=%s): sync failed: %s', self.model_name, ct_instance.id, exc)
        return exc

    def get_detailed_ct_instance(self, ct_instance: ct.Model) -> ct.Model:
        return ct_instance

    def sync_instance(
        self, ct_instance: ct.Model, instance: _M | None = None, *, delete: bool = True, **extra_fields: Any,
    ) -> _M:
        pre_sync_extra_fields = self.pre_sync_instance(ct_instance, delete=delete, **extra_fields)
        if pre_sync_extra_fields:
            extra_fields.update(pre_sync_extra_fields)
        created = False
        metadata_modified = False
        updated_fields: list[str] = []
        if instance is None:
            try:
                instance = self.get_instance(ct_instance)
            except ObjectDoesNotExist:
                pass
        if instance is None or not self.is_instance_synced(ct_instance, instance):
            ct_instance = self.get_detailed_ct_instance(ct_instance)
            field_values = self.process_field_values(
                self.exclude_field_values(self.get_field_values(ct_instance, **extra_fields)))
            regular_field_values = self.filter_regular_field_values(field_values)
            if instance is None:
                instance, created = self.get_or_create_instance(ct_instance, regular_field_values)
            if not created:
                updated_regular_fields = self.update_regular_fields(instance, regular_field_values)
                updated_fields.extend(updated_regular_fields)
            updated_file_fields = self.update_file_fields(instance, self.filter_file_field_values(field_values))
            if updated_file_fields:
                metadata_modified = True
                updated_fields.extend(updated_file_fields)
        if self._has_tb_id and getattr(instance, TB_ID_FIELD_NAME) != ct_instance.id:
            setattr(instance, TB_ID_FIELD_NAME, ct_instance.id)
            updated_fields.append(TB_ID_FIELD_NAME)
        if self._has_tb_deleted and getattr(instance, TB_DELETED_FIELD_NAME):
            setattr(instance, TB_DELETED_FIELD_NAME, False)
            updated_fields.append(TB_DELETED_FIELD_NAME)
        if metadata_modified:
            updated_fields.append(TB_METADATA_FIELD_NAME)
        if updated_fields:
            instance.save(update_fields=updated_fields)
        if created:
            self.log.info('%s(tb_id=%s): new', self.model_name, ct_instance.id)
        elif updated_fields:
            self.log.info('%s(tb_id=%s): modified: %s', self.model_name, ct_instance.id, ', '.join(updated_fields))
        else:
            self.log.info('%s(tb_id=%s): not modified', self.model_name, ct_instance.id)
        self.post_sync_instance(ct_instance, instance, created, delete=delete, **extra_fields)
        return instance

    def pre_sync_collection(
        self, collection: Iterable[ct.Model], *, delete: bool = True, **extra_fields: Any,
    ) -> FieldValues | None:
        return None

    def post_sync_collection(self, collection: Iterable[ct.Model], *, delete: bool = True, **extra_fields: Any) -> None:
        pass

    def pre_sync_instance(
        self, ct_instance: ct.Model, *, delete: bool = True, **extra_fields: Any,
    ) -> FieldValues | None:
        return None

    def post_sync_instance(
        self, ct_instance: ct.Model, instance: models.Model, created: bool, *, delete: bool = True, **extra_fields: Any,
    ) -> None:
        pass

    def sync_file(self, instance: models.Model, field_name: str, url: str | None, *, save: bool = True) -> bool:
        metadata = TeachbaseMetadata(instance)
        field_metadata = metadata.field(field_name)
        field_file: FieldFile = getattr(instance, field_name)
        modified = False
        if not url:
            if field_file:
                field_file.delete(save=save)
                modified = True
            if field_metadata:
                field_metadata.clear()
                modified = True
        else:
            ct_file = self.client.get_file(url, etag=field_metadata.get('etag'))
            if ct_file:
                name = str(uuid.uuid4())
                ext = url.rpartition('.')[2]
                if ext and ext.isalnum():
                    name = f'{name}.{ext}'
                with ct_file:
                    field_file.save(name=name, content=File(ct_file), save=save)
                field_metadata.clear()
                field_metadata['url'] = url
                field_metadata['etag'] = ct_file.etag
                modified = True
        if modified:
            metadata.set_instance_metadata()
            if save:
                metadata.save_instance()
        return modified

    def prepare_get_kwargs(self, ct_instance: ct.Model | ct.Id) -> dict[str, Any]:
        if isinstance(ct_instance, ct.Id):
            tb_id = ct_instance
        else:
            tb_id = ct_instance.id
        return {'tb_id': tb_id}

    def get_instance(self, ct_instance: ct.Model | ct.Id) -> _M:
        return self.model_cls.objects.get(**self.prepare_get_kwargs(ct_instance))

    def get_or_create_instance(
        self, ct_instance: ct.Model | ct.Id, regular_field_values: FieldValues,
    ) -> tuple[_M, bool]:
        return self.model_cls.objects.get_or_create(
            **self.prepare_get_kwargs(ct_instance), defaults=regular_field_values)

    def delete(self, *, exclude_ids: Iterable[PK]) -> None:
        self.delete_queryset(self.get_queryset_for_delete(exclude_ids=exclude_ids))

    def get_queryset_for_delete(self, *, exclude_ids: Iterable[PK]) -> QuerySet[_M]:
        return self.model_cls.objects.exclude(pk__in=exclude_ids)

    def is_instance_synced(self, ct_instance: ct.Model, instance: _M) -> bool:
        if self._has_tb_deleted and getattr(instance, TB_DELETED_FIELD_NAME):
            return False
        if not self._has_updated_at:
            return False
        if ct_instance.updated_at is None or instance.updated_at is None:
            return False
        assert isinstance(ct_instance.updated_at, datetime.datetime)
        assert isinstance(instance.updated_at, datetime.datetime)
        return ct_instance.updated_at == instance.updated_at

    def exclude_field_values(self, field_values: FieldValues) -> FieldValues:
        if self.exclude_fields:
            for field in self.exclude_fields:
                del field_values[field]
        return field_values

    def filter_regular_field_values(self, field_values: FieldValues) -> FieldValues:
        return {field: value for field, value in field_values.items() if field not in self._file_fields}

    def filter_file_field_values(self, field_values: FieldValues) -> FieldValues:
        return {field: value for field, value in field_values.items() if field in self._file_fields}

    def update_regular_fields(self, instance: models.Model, field_values: FieldValues) -> list[str]:
        updated_fields: list[str] = []
        for field, value in field_values.items():
            old_value = getattr(instance, field)
            if value is not old_value and value != old_value:
                setattr(instance, field, value)
                updated_fields.append(field)
        return updated_fields

    def update_file_fields(self, instance: models.Model, field_values: FieldValues) -> list[str]:
        updated_fields: list[str] = []
        for field, url in field_values.items():
            modified = self.sync_file(instance, field, url, save=False)
            if modified:
                updated_fields.append(field)
        return updated_fields


class ReverseSyncController(BaseSyncController[_M]):
    """Базовый класс контроллера синхронизации в «обратном» направлении.

    «Обратное» направление — из проекта в Teachbase.
    """

    def get_project_collection(self) -> Iterable[_M]:
        return self.model_cls.objects.filter(tb_deleted=False)

    def get_teachbase_collection(self) -> Iterable[ct.Model]:
        raise NotImplementedError

    def is_instance_synced(self, instance: _M, ct_instance: ct.Model) -> bool:
        raise NotImplementedError

    def update_in_teachbase(self, instance: _M) -> None:
        raise NotImplementedError

    def create_in_teachbase(self, instance: _M) -> None:
        raise NotImplementedError

    def delete_from_teachbase(self, ct_instance: ct.Model) -> None:
        raise NotImplementedError

    def sync(self) -> None:
        instances = self.get_project_collection()
        ct_instances = self.get_teachbase_collection()
        self.sync_collection(instances, ct_instances)

    def sync_collection(self, instances: Iterable[_M], ct_instances: Iterable[ct.Model]) -> None:
        ct_id_instance_map = {ct_instance.id: ct_instance for ct_instance in ct_instances}
        new_instances: list[_M] = []
        for instance in instances:
            tb_id = instance.tb_id
            if tb_id is None:
                new_instances.append(instance)
            elif tb_id not in ct_id_instance_map:
                self.log.warning('%s(tb_id=%s): need to recreate', self.model_name, tb_id)
                new_instances.append(instance)
            else:
                ct_instance = ct_id_instance_map.pop(tb_id)
                self.sync_instance(instance, ct_instance)
        if new_instances:
            self.batch_create_in_teachbase(new_instances)
        if ct_id_instance_map:
            self.batch_delete_from_teachbase(ct_id_instance_map.values())
        self.post_sync_collection(instances, ct_instances)

    def post_sync_collection(self, instances: Iterable[_M], ct_instances: Iterable[ct.Model]) -> None:
        pass

    def sync_instance(self, instance: _M, ct_instance: ct.Model) -> None:
        if self.is_instance_synced(instance, ct_instance):
            self.log.info('%s(tb_id=%s): not modified', self.model_name, ct_instance.id)
        else:
            self.log.info('%s(tb_id=%s): modified', self.model_name, ct_instance.id)
            self.update_in_teachbase(instance)
        self.post_sync_instance(instance, ct_instance)

    def post_sync_instance(self, instance: _M, ct_instance: ct.Model) -> None:
        pass

    def batch_create_in_teachbase(self, instances: Iterable[_M]) -> None:
        for instance in instances:
            self.log.info('%s(pk=%s): create', self.model_name, instance.pk)
            self.create_in_teachbase(instance)

    def batch_delete_from_teachbase(self, ct_instances: Iterable[ct.Model]) -> None:
        for ct_instance in ct_instances:
            self.log.info('%s(tb_id=%s): delete', self.model_name, ct_instance.id)
            self.delete_from_teachbase(ct_instance)


class PruneController(ModelController[_M]):
    """Базовый класс контроллера для удаления «осиротевших» объектов."""

    def prune(self):
        self.delete_queryset(self.get_queryset_for_prune())

    def get_queryset_for_prune(self) -> QuerySet[_M]:
        raise NotImplementedError
