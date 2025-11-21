from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.django.models import created_at_field, teachbase_deleted_field, teachbase_id_field, updated_at_field

from . import installed


class LabelGroup(models.Model):
    name = models.CharField(_('Name'), max_length=255)

    created_at = created_at_field(null=True)
    updated_at = updated_at_field(null=True)

    tb_id = teachbase_id_field(null=True)
    tb_deleted = teachbase_deleted_field()

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:labels.LabelGroup', 'Group')
        verbose_name_plural = pgettext_lazy('model:labels.LabelGroup', 'Groups')

    def __str__(self):
        return self.name


class Label(models.Model):
    name = models.CharField(_('Name'), max_length=255, db_index=True)
    group = models.ForeignKey(
        'labels.LabelGroup', verbose_name=pgettext_lazy('model:labels.LabelGroup', 'Group'),
        related_name='labels', related_query_name='label', on_delete=models.CASCADE,
    )

    created_at = created_at_field(null=True)
    updated_at = updated_at_field(null=True)

    tb_id = teachbase_id_field(null=True)
    tb_deleted = teachbase_deleted_field()

    def __str__(self):
        return f'{self.group.name}: {self.name}'

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:labels.Label', 'Subgroup')
        verbose_name_plural = pgettext_lazy('model:labels.Label', 'Subgroups')
        constraints = [
            models.UniqueConstraint(
                'group', Lower('name'),
                condition=models.Q(tb_deleted=False),
                name='%(app_label)s_%(class)s_group_name_uniq',
            ),
        ]
        ordering = ['group', 'name']
