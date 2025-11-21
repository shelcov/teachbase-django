from __future__ import annotations

import io
from typing import TYPE_CHECKING, Any, Iterable, TypeVar
from unittest import mock

import factory
from django.db.models import QuerySet
from django.db.models.fields.files import FieldFile

from teachbase.client import TeachbaseClient


try:
    import zoneinfo
except ImportError:
    from backports import zoneinfo


if TYPE_CHECKING:
    from django.db.models import Model


TZ_MSK = zoneinfo.ZoneInfo('Europe/Moscow')


def _merge_dicts(*dicts: dict) -> dict:
    result = {}
    for dct in dicts:
        result.update(dct)
    return result


_M = TypeVar('_M')


def stariter(*items):
    return iter(items)


def extract_field_value(instance, lookup):
    value = instance
    for name in lookup.split('__'):
        value = getattr(value, name)
    if isinstance(value, FieldFile):
        if not value:
            return None
        with value:
            return value.read().decode()
    return value


def extract_fields(instance, *fields: str) -> dict[str, Any]:
    return {field: extract_field_value(instance, field) for field in fields}


def assert_fields(instance_or_iterable: _M | Iterable[_M], *expected_dicts: dict[str], **fields) -> None:
    instances: Iterable[_M]
    expected_dicts: Iterable[dict[str]]
    if isinstance(instance_or_iterable, Iterable):
        instances = instance_or_iterable
        if not expected_dicts:
            assert fields
            expected_dicts = (fields,) * len(instances)
        elif fields:
            expected_dicts = tuple(_merge_dicts(expected, fields) for expected in expected_dicts)
    else:
        instances = (instance_or_iterable,)
        if expected_dicts:
            assert len(expected_dicts) == 1
            assert not fields
        else:
            assert fields
            expected_dicts = (fields,)
    assert len(instances) == len(expected_dicts)
    for index, (instance, expected) in enumerate(zip(instances, expected_dicts)):
        actual = extract_fields(instance, *expected)
        assert actual == expected, f'at index: {index}'


def factory_sequence(*items) -> factory.Sequence:
    item_iter = iter(items)
    return factory.Sequence(lambda _: next(item_iter))


def instance_from_dict(factory: factory.Factory, dct: dict, *, exclude: Iterable[str] | str | None = None):
    if exclude:
        if isinstance(exclude, str):
            exclude = (exclude,)
        dct = {key: value for key, value in dct.items() if key not in exclude}
    return factory(**dct)


def values_list(qs_or_model: QuerySet | Model, *fields, order_by: str | Iterable[str] | None = 'tb_id') -> list:
    if isinstance(qs_or_model, QuerySet):
        qs = qs_or_model
    else:
        qs = qs_or_model.objects.all()
    if order_by:
        if isinstance(order_by, str):
            order_by = [order_by]
        qs = qs.order_by(*order_by)
    return list(qs.values_list(*fields, flat=(len(fields) == 1)))


class TeachbaseClientFileMock(io.BytesIO):

    def __init__(self, __binary: bytes | str | None = None, /, *, etag: str | None = None) -> None:
        if isinstance(__binary, str):
            __binary = __binary.encode()
        super().__init__(__binary)
        self.etag = etag


def _teachbase_client_get_file_mock(url: str, etag: str | None) -> TeachbaseClientFileMock:
    return TeachbaseClientFileMock(url, etag=etag)


class TeachbaseClientMock(TeachbaseClient, mock.NonCallableMock):
    pass


def create_teachbase_client_mock() -> TeachbaseClientMock:
    teachbase_client_mock = mock.NonCallableMock(spec_set=TeachbaseClient)
    teachbase_client_mock.get_file.side_effect = _teachbase_client_get_file_mock
    return teachbase_client_mock
