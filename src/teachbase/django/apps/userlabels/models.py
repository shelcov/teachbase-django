from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import pgettext_lazy

from . import installed


class UserLabel(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name=pgettext_lazy('model:users.User', 'User'),
        related_name='+', on_delete=models.CASCADE,
    )
    label = models.ForeignKey(
        'labels.Label', verbose_name=pgettext_lazy('model:labels.Label', 'Subgroup'),
        related_name='+', on_delete=models.CASCADE,
    )

    def __str__(self):
        return f'{self.user}: {self.label}'

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:userlabels.UserLabel', 'User label')
        verbose_name_plural = pgettext_lazy('model:userlabels.UserLabel', 'User labels')
        unique_together = ['user', 'label']
