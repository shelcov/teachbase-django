from teachbase.django.settings import from_environ


INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'teachbase.django.apps.users',
    'teachbase.django.apps.labels',
    'teachbase.django.apps.courses',
    'teachbase.django.apps.programs',
    'teachbase.django.apps.eduprograms',
    'teachbase.django.apps.customfields',
    'teachbase.django.apps.coursestats',
    'teachbase.django.apps.userlabels',
    'teachbase.django.apps.usercustomfields',
    'teachbase.django.apps.webinars',
    'teachbase.django.apps.offlineevents',
]
AUTH_USER_MODEL = 'users.User'
USE_TZ = True
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': from_environ(name='POSTGRES_DB'),
        'USER': from_environ(name='POSTGRES_USER'),
        'PASSWORD': from_environ(name='POSTGRES_PASSWORD'),
        'HOST': from_environ('localhost', name='POSTGRES_HOST'),
        'PORT': from_environ(5432, name='POSTGRES_PORT'),
    },
}
MEDIA_ROOT = None
