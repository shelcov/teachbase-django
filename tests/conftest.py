from __future__ import annotations

import datetime
import importlib
import inspect
import operator
from collections.abc import Iterator
from typing import TYPE_CHECKING

import factory
import pytest
import pytest_factoryboy
# XXX: Не является публичным API.
from pytest_factoryboy.fixture import Box, get_model_name

from tests.testlib import TZ_MSK, create_teachbase_client_mock


if TYPE_CHECKING:
    from types import ModuleType


_conftest_locals = Box(locals())


def _factory_cls_iter(module: ModuleType) -> Iterator[factory.Factory]:
    return map(
        operator.itemgetter(1), inspect.getmembers(
            module, lambda v: inspect.isclass(v) and not v.__name__.startswith('_') and issubclass(v, factory.Factory)))


def register_factories(import_path: str, *, prefix: str | None = None) -> None:
    module = importlib.import_module(f'tests.{import_path}')
    model_name = None
    for factory_cls in _factory_cls_iter(module):
        factory_name = factory_cls.__name__
        assert factory_name.endswith('Factory'), factory_cls
        if prefix:
            factory_cls.__name__ = f'{prefix}_{factory_name}'
            model_name = get_model_name(factory_cls)
            model_name = f'{prefix}_{model_name}'
        try:
            pytest_factoryboy.register(factory_cls, model_name, _caller_locals=_conftest_locals)
        finally:
            if prefix:
                factory_cls.__name__ = factory_name


register_factories('apps.factories.django')
register_factories('apps.factories.client', prefix='ct')


@pytest.fixture(scope='session', autouse=True)
def faker_session_locale():
    return ['ru_RU']


@pytest.fixture
def teachbase_client():
    return create_teachbase_client_mock()


@pytest.fixture(scope='session')
def media_root(tmp_path_factory):
    return tmp_path_factory.mktemp('media_root')


@pytest.fixture(autouse=True)
def setup(settings, media_root):
    settings.MEDIA_ROOT = media_root


@pytest.fixture
def msk_now():
    return datetime.datetime.now(tz=TZ_MSK)
