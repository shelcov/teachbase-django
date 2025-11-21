from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.client import types as ct

from teachbase.django.models import MappedChoices, teachbase_deleted_field, teachbase_id_field

from . import installed


class CustomField(models.Model):

    class Type(MappedChoices, mapped=ct.CustomField.Type):
        STRING = 'string', pgettext_lazy('Custom field type', 'string')
        NUMBER = 'number', pgettext_lazy('Custom field type', 'number')
        DATE = 'date', pgettext_lazy('Custom field type', 'date')

    name = models.CharField(_('Name'), max_length=255)
    type = models.CharField(_('Type'), max_length=32, choices=Type.choices)
    position = models.PositiveIntegerField(_('Position'))
    visible = models.BooleanField(pgettext_lazy('Custom field', 'Visible'), default=True)
    editable = models.BooleanField(pgettext_lazy('Custom field', 'Editable'), default=True)

    tb_id = teachbase_id_field(null=True)
    tb_deleted = teachbase_deleted_field()

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:customfields.CustomField', 'Custom field')
        verbose_name_plural = pgettext_lazy('model:customfields.CustomField', 'Custom fields')

    def __str__(self):
        return self.name
