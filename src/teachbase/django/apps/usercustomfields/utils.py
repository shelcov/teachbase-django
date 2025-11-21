from __future__ import annotations

import datetime
import enum
from typing import TYPE_CHECKING, Any

from django.utils.translation import pgettext

from teachbase.django.apps.customfields.models import CustomField


if TYPE_CHECKING:
    NativeValueType = None | str | int | float | datetime.date
    PrimitiveValueType = None | str | int | float


class _InvalidValue(enum.Enum):
    INVALID_VALUE = 'INVALID_VALUE'

    def __str__(self) -> str:
        return pgettext('Custom field', '<invalid value>')

    def __repr__(self) -> str:
        return '<INVALID_VALUE>'


INVALID_VALUE = _InvalidValue.INVALID_VALUE


def serialize_value(value: NativeValueType, custom_field_type: CustomField.Type) -> PrimitiveValueType:
    if not isinstance(custom_field_type, CustomField.Type):
        raise ValueError(f'unexpected custom_field_type: {custom_field_type!r}')

    if value is None:
        return None

    if custom_field_type is CustomField.Type.STRING:
        if not isinstance(value, str):
            raise ValueError(f'string expected, got: {value!r}')
        return value

    if custom_field_type is CustomField.Type.NUMBER:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return value
        raise ValueError(f'int or float expected, got: {value!r}')

    if custom_field_type is CustomField.Type.DATE:
        if not isinstance(value, datetime.date):
            raise ValueError(f'datetime.date expected, got: {value!r}')
        return value.strftime('%Y-%m-%d')

    assert False, 'should not reach here'


def deserialize_value(raw_value: Any, custom_field_type: CustomField.Type) -> NativeValueType:
    if not isinstance(custom_field_type, CustomField.Type):
        raise ValueError(f'unexpected custom_field_type: {custom_field_type!r}')

    if raw_value is None:
        return None

    if custom_field_type is CustomField.Type.STRING:
        return str(raw_value)

    if custom_field_type is CustomField.Type.NUMBER:
        if isinstance(raw_value, (int, float)) and not isinstance(raw_value, bool):
            return raw_value
        if not isinstance(raw_value, str):
            raise ValueError(f'int, float, or string expected, got: {raw_value!r}')
        try:
            return int(raw_value)
        except ValueError:
            pass
        try:
            return float(raw_value)
        except ValueError:
            raise ValueError(f'invalid numeric literal: {raw_value!r}')

    if custom_field_type is CustomField.Type.DATE:
        if not isinstance(raw_value, str):
            raise ValueError(f'isoformat string expected, got: {raw_value!r}')
        try:
            return datetime.date.fromisoformat(raw_value)
        except ValueError:
            raise ValueError(f'invalid isoformat string: {raw_value!r}')

    assert False, 'should not reach here'
