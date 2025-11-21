import itertools
import random

import factory
import faker

from tests.testlib import TZ_MSK


_tb_id_counter = itertools.count(1)


tb_id_factory = factory.Sequence(lambda _: 8 * 10 ** 8 + next(_tb_id_counter) * 100 + random.randint(0, 99))
name_factory = factory.Faker('sentence', nb_words=3)
text_factory = factory.Faker('sentence', nb_words=10)
bool_factory = factory.Faker('boolean')
datetime_factory = factory.Faker('past_datetime', tzinfo=TZ_MSK)
duration_factory = factory.Faker('random_int', min=0, max=36000, step=1800)
url_factory = factory.Faker('url')
score_factory = factory.Faker('random_int', min=0, max=100)
position_factory = factory.Faker('random_int', min=1, max=10)
count_factory = factory.Faker('random_int', min=0, max=10)
email_factory = factory.Faker('ascii_safe_email')
phone_factory = factory.Faker('numerify', text='79#########')
first_name_factory = factory.Faker('first_name', locale='ru_RU')
last_name_factory = factory.Faker('last_name', locale='ru_RU')
role_id_factory = factory.Faker('random_element', elements=[1, 2, 4, 127])


def enum_factory(enum_cls):
    return factory.Faker('random_element', elements=enum_cls)


# См. https://github.com/FactoryBoy/factory_boy/issues/854
_boolean_faker = faker.Faker().boolean
_maybe_decider = factory.LazyFunction(_boolean_faker)


def optional(fake):
    """Поле, которое может отсутствовать."""
    return factory.Maybe(_maybe_decider, fake)


def nullable(fake):
    """Поле, которое обязательно присутствует, но может быть null."""
    return factory.Maybe(_maybe_decider, fake, None)


def one_of(yes_fake, no_fake):
    return factory.Maybe(_maybe_decider, yes_fake, no_fake)
