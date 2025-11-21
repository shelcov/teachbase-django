from __future__ import annotations

from typing import TYPE_CHECKING, Literal, overload

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db import models
from django.utils.translation import pgettext_lazy

from teachbase.django.apps.customfields.models import CustomField

from . import installed
from .utils import INVALID_VALUE, deserialize_value, serialize_value


if TYPE_CHECKING:
    from .utils import NativeValueType


class UserCustomField(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    custom_field = models.ForeignKey(
        'customfields.CustomField', verbose_name=pgettext_lazy('model:customfields.CustomField', 'Custom field'),
        related_name='+', on_delete=models.CASCADE,
    )
    raw_value = models.JSONField(pgettext_lazy('Custom field', 'value'), null=True)

    # Не используем поле tb_id. Через API доступно поле id, но можно обойтись без него, для установки/смены значения
    # поля достаточно CustomField.tb_id и User.tb_id. Для удаления нужен id, но вместо удаления можно устанавливать
    # значение в null (мы и так трактуем null как отсутствие значения), более того, некоторые методы в API удаляют
    # запись при передаче значения null (другие методы при этом меняют значение на null, а не удаляют
    # запись ­-- неконсистентность API).

    # Также удаляем запись при удалении на стороне TB (не используем поле tb_deleted). Если понадобится -- добавить.

    def __str__(self):
        return f'{self.user}: {self.custom_field}: {self.raw_value}'

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:usercustomfields.UserCustomField', 'User custom field')
        verbose_name_plural = pgettext_lazy('model:usercustomfields.UserCustomField', 'User custom fields')
        unique_together = ['user', 'custom_field']

    @overload
    def get_value(self, *, raise_exception: Literal[True]) -> NativeValueType:
        ...

    @overload
    def get_value(self, *, raise_exception: Literal[False]) -> NativeValueType | Literal[INVALID_VALUE]:
        ...

    def get_value(self, *, raise_exception: bool = False) -> NativeValueType | Literal[INVALID_VALUE]:
        try:
            custom_field_type = self._get_custom_field_type()
            return deserialize_value(self.raw_value, custom_field_type)
        except ValueError:
            if raise_exception:
                raise
        return INVALID_VALUE

    def set_value(self, value: NativeValueType) -> None:
        self.raw_value = serialize_value(value, self._get_custom_field_type())

    def _get_custom_field_type(self) -> CustomField.Type:
        try:
            custom_field = self.custom_field
        except ObjectDoesNotExist:
            raise ValueError('custom_field is not set, cannot validate unknown type')
        try:
            return CustomField.Type(custom_field.type)
        except ValueError:
            raise ValueError(f'invalid custom_field.type: {custom_field.type!r}')
