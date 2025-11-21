from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from teachbase.client import types as ct

from teachbase.django.models import created_at_field, teachbase_deleted_field, teachbase_id_field, updated_at_field

from . import installed


class User(AbstractUser):
    phone = models.CharField(_('Phone'), max_length=255, blank=True)
    role_id = models.PositiveIntegerField(_('Role ID'), default=ct.User.Role.LISTENER)

    created_at = created_at_field(null=True)
    updated_at = updated_at_field(null=True)

    tb_id = teachbase_id_field(null=True)
    tb_deleted = teachbase_deleted_field()

    date_joined = None

    REQUIRED_FIELDS = []

    class Meta:
        abstract = not installed
        verbose_name = pgettext_lazy('model:users.User', 'User')
        verbose_name_plural = pgettext_lazy('model:users.User', 'Users')

    def clean(self) -> None:
        if self.phone:
            self.phone = ''.join(filter(lambda c: 47 < ord(c) < 58, self.phone))
        if '@' in self.username:
            if not self.email:
                self.email = self.username
        elif self.username and not self.phone:
            self.phone = self.username
        self.username = self.email or self.phone
        assert self.username

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
