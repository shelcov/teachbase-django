# teachbase-django

## Разработка

### Переменные окружения (.env)

#### Обязательные переменные

```shell
# Postgres
DB_USER=user
DB_PASSWORD=changeme
```

#### Опциональные переменные

```shell
# Postgres
DB_NAME=dbname
DB_HOST=127.0.0.2
DB_PORT=54320

# Демо-проект
DJANGO_SETTINGS_MODULE=demo.settings
TEACHBASE_CLIENT_ID=...
TEACHBASE_CLIENT_SECRET=...
TEACHBASE_BASE_URL=https://custom.teachbase.ru/

# Teachbase PyPI
PIP_EXTRA_INDEX_URL=https://user:password@pypi.teachbasetest.ru/

# Добавить src в sys.path
PYTHONPATH=src
```
