# Kittygram

## Локальный запуск

Из корня репозитория в PowerShell при запущенном Docker Desktop выполните команду `Copy-Item .env.example .env`, если файл `.env` ещё не создан. Замените `replace_password` и `replace_secret_key` разными случайными значениями.

```sh
docker compose up -d --build
docker compose ps -a
```

[Kittygram](http://localhost:9000/) · [Админка](http://localhost:9000/admin/) · [API](http://localhost:9000/api/cats/)

Для входа зарегистрируйтесь в интерфейсе. Администратора можно создать командой `docker compose exec backend python manage.py createsuperuser`.

При запуске бэкенд выполняет миграции и собирает статику. Контейнер frontend копирует сборку React в общий том static и завершается с кодом 0. Nginx обслуживает статику и фотографии из тома media. База хранится в pg_data. Для остановки используйте `docker compose stop`.

## Проверки

```sh
docker compose exec backend python manage.py test
docker compose exec gateway nginx -t
docker build --target build -t kittygram_frontend_tests frontend
docker run --rm -e CI=true kittygram_frontend_tests npm test -- --watchAll=false --runInBand
```

При push в main GitHub Actions запускает Ruff, тесты Django, проверки структуры репозитория и тесты React. Затем собирает три образа и проверяет временный запуск приложения с загрузкой фотографии.

Для отправки образов в Docker Hub задайте в GitHub Actions Secrets переменные `DOCKER_USERNAME` и `DOCKER_PASSWORD` (токен с правом записи). Для уведомления после публикации нужны `TELEGRAM_TOKEN` и `TELEGRAM_TO`. Без соответствующих секретов внешние действия пропускаются.

## Развёртывание

Для запуска из опубликованных образов на сервере добавьте в `.env` логин `DOCKER_USERNAME`, укажите домен в `ALLOWED_HOSTS` и полный HTTPS-адрес в `CSRF_TRUSTED_ORIGINS`. Для конкретной версии задайте `IMAGE_TAG` равным SHA коммита. По умолчанию используется `latest`.

```sh
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d
```

На внешнем Nginx направьте запросы домена Kittygram на `127.0.0.1:9000`, а домена Taski на `127.0.0.1:8000`, сохраняя заголовок Host. Для полной проверки из корня проекта через `python -m pytest` установите зависимости из backend/requirements.txt, экспортируйте переменные окружения и внесите в tests.yml оба публичных HTTPS-адреса и логин Docker Hub. Локальные адреса предназначены только для работы на своём компьютере.
