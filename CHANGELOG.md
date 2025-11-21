# Changelog


## 0.13.2

* Исправлена ошибка в контролере синхронизации материалов курса происходящая по причине переноса заданий между секциями.
  (PJD-8815)

## 0.13.1

* В модели `CourseSession` для поля `infinitely` разрешено null


## 0.13.0

* Доработан `EduProgramSessionItemSyncController`.  Реализована поддержка  вебинаров
  и мероприятий в составе программы
* В модель `EduProgramSessionItem` добавлены offline_event, webinar

* Актуализированы миграции


## 0.12.0

* Добавлена поддержка вебинаров.
* Добавлены модели: `Webinar`, `WebinarPersonalLink`, `WebinarParticipant`, `WebinarUserStat`.
* Добавлены контроллеры:
  * `WebinarController` - синхронизация вебинаров.
  * `WebinarUserStatController` - синхронизация статистики пользователя по вебинару.

## 0.11.0

* Переопределено поведение метода `handle_instance_sync_exception` в контроллере `SyncController`.
Все exceptions `isinstance(exp, TeachbaseError)` пропускались и не запускался raise.
В данной версии пакета все exceptions `isinstance(exp, TeachbaseError)` вызывают исключение,
кроме наследников `NotFound` и `AlreadyRegistered`.
* Добавлен `max_length=510` для атрибута `apply_url` в модели `CourseSession`.

## 0.10.0

* До данной версии Changelog не заполнялся.
