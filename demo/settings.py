from pathlib import Path

from teachbase.django.settings import from_environ


BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = 'django-insecure-mgglp0(f@c=99%ih_ajw)vzu#ixj91t6&gr$hman5y%wzs%et%'
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'django_extensions',
    'nested_inline',
    'teachbase.django.apps.users',
    'teachbase.django.apps.labels',
    'teachbase.django.apps.courses',
    'teachbase.django.apps.programs',
    'teachbase.django.apps.offlineevents',
    'teachbase.django.apps.eduprograms',
    'teachbase.django.apps.customfields',
    'teachbase.django.apps.coursestats',
    'teachbase.django.apps.userlabels',
    'teachbase.django.apps.usercustomfields',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'demo.urls'
WSGI_APPLICATION = 'demo.wsgi.application'
AUTH_USER_MODEL = 'users.User'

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
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[ %(levelname)-7s ] %(asctime)s %(name)s: %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
MEDIA_URL = 'media/'
STATIC_ROOT = BASE_DIR / 'static'
MEDIA_ROOT = BASE_DIR / 'media'

TEACHBASE_CLIENT = 'demo.teachbase.client'
