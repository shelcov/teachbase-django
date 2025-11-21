from __future__ import annotations

import enum
from typing import TYPE_CHECKING, ClassVar, Type, TypeVar

from django.apps import apps
from django.db import models
from django.db.models.enums import ChoicesMeta
from django.utils.translation import gettext_lazy as _


if TYPE_CHECKING:
    OptBool = bool | None


TeachbaseIdField = models.IntegerField


def teachbase_id_field(
    null: OptBool = None, blank: OptBool = None, unique: OptBool = None, db_index: OptBool = None,
    editable: OptBool = None,
) -> TeachbaseIdField:
    if null is None:
        null = False
    if blank is None:
        blank = null
    options = {'null': null, 'blank': blank}
    if unique is None or unique:
        options['unique'] = True
    elif db_index is None or db_index:
        options['db_index'] = True
    if not editable:
        options['editable'] = False
    return TeachbaseIdField(_('Teachbase ID'), **options)


def teachbase_metadata_field() -> models.JSONField:
    return models.JSONField(_('Teachbase metadata'), editable=False, default=dict)


def teachbase_deleted_field() -> models.BooleanField:
    return models.BooleanField(_('Deleted from Teachbase'), editable=False, default=False, db_index=True)


def _dt_field(verbose_name: str, null: OptBool = None, blank: OptBool = None) -> models.DateTimeField:
    if null is None:
        null = False
    if blank is None:
        blank = null
    return models.DateTimeField(verbose_name, editable=False, null=null, blank=blank)


def created_at_field(null: OptBool = None, blank: OptBool = None) -> models.DateTimeField:
    return _dt_field(_('Created at'), null=null, blank=blank)


def updated_at_field(null: OptBool = None, blank: OptBool = None) -> models.DateTimeField:
    return _dt_field(_('Updated at'), null=null, blank=blank)


def get_model_or_none(app_label, model_name=None, require_ready=True) -> Type[models.Model] | None:
    try:
        return apps.get_model(app_label, model_name, require_ready=require_ready)
    except LookupError:
        return None


_DT = TypeVar('_DT', bound=models.TextChoices)
_CT = TypeVar('_CT', bound=enum.Enum)


def _enum_to_dict(enum_cls: Type[_DT]) -> dict[str, _DT]:
    return {member.name: member for member in enum_cls}


class MappedChoicesMeta(ChoicesMeta):
    _ct_dt_cls_mapping: ClassVar[dict[Type[_CT], Type[_DT]]] = {}
    _dt_ct_cls_mapping: ClassVar[dict[Type[_DT], Type[_CT]]] = {}

    def __new__(cls, name, bases, namespace, *, mapped=None):
        dt_enum = super().__new__(cls, name, bases, namespace)
        if mapped:
            dt_enum_dict = _enum_to_dict(dt_enum)
            ct_enum_dict = _enum_to_dict(mapped)
            assert dt_enum_dict.keys() == ct_enum_dict.keys()
            dt_enum._ct_dt_value_mapping = {member: dt_enum_dict[name] for name, member in ct_enum_dict.items()}
            dt_enum._dt_ct_value_mapping = {dt: ct for ct, dt in dt_enum._ct_dt_value_mapping.items()}
            cls._ct_dt_cls_mapping[mapped] = dt_enum
            cls._dt_ct_cls_mapping[dt_enum] = mapped
        return dt_enum

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # Только для Python 3.8, где не принимаются **kwargs
        return super().__prepare__(name, bases)


class MappedChoices(models.TextChoices, metaclass=MappedChoicesMeta):
    _ct_dt_value_mapping: ClassVar[dict[_CT, _DT]]
    _dt_ct_value_mapping: ClassVar[dict[_DT, _CT]]

    @classmethod
    def map(cls, value: _CT) -> _DT:
        return cls._ct_dt_cls_mapping[type(value)]._ct_dt_value_mapping[value]

    @classmethod
    def reverse_map(cls, value: _DT | str) -> _CT:
        if not isinstance(value, cls):
            assert cls is not MappedChoices, 'reverse_map() is only allowed for subclasses'
            value = cls(value)
        return cls._dt_ct_value_mapping[value]
