# Kittygram

Kittygram помогает владельцам кошек делиться фотографиями питомцев и вести список их достижений. После регистрации и входа можно просматривать карточки других пользователей, добавлять кошек, редактировать и удалять карточки. В карточке указывают кличку, год рождения и окрас. К ней можно прикрепить фотографию и добавить достижения.

## Технологии

- React отображает карточки и формы в браузере.
- Python 3.10, Django, Django REST Framework и Djoser обслуживают API и учётные записи. Gunicorn запускает приложение.
- PostgreSQL 13 хранит данные. Nginx выдаёт файлы и направляет запросы к API и панели администратора.
- Docker Compose запускает сервисы. GitHub Actions проверяет проект и публикует образы в Docker Hub.

## Локальный запуск

Скачайте репозиторий командой `git clone https://github.com/Reypunta/kittygram_final.git` и перейдите в него командой `cd kittygram_final`.

Из корня репозитория в PowerShell при запущенном Docker Desktop выполните команду `Copy-Item .env.example .env`, если файл `.env` ещё не создан. Замените `replace_password` и `replace_secret_key` разными случайными значениями.

| Переменные в `.env` | Как заполнить |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER` | Имя базы и пользователь. Для первого запуска можно оставить `kittygram` в обоих полях. |
| `POSTGRES_PASSWORD` | Пароль пользователя PostgreSQL. Укажите его до создания тома базы данных. |
| `DB_HOST`, `DB_PORT` | В сети Compose оставьте `db` и `5432`. |
| `SECRET_KEY` | Отдельный случайный ключ Django. Для генерации каждого секрета можно выполнить `python -c "import secrets; print(secrets.token_urlsafe(50))"`. |
| `DEBUG` | В разработке можно задать `True`. В production отладка принудительно выключена. |
| `USE_SQLITE` | По умолчанию `False` для PostgreSQL. Для временных локальных проверок можно задать `True`. Файл SQLite внутри контейнера теряется при его пересоздании. В production всегда используется PostgreSQL. |
| `ALLOWED_HOSTS` | Имена хостов через запятую без пробелов и схемы. Сохраните `127.0.0.1` для проверок контейнеров. |

Храните `.env` только на машине, где запускаете проект. В Git добавляйте только шаблон без секретов.

```sh
docker compose up -d --build
docker compose ps -a
```

[Kittygram](http://localhost:9000/) · [Админка](http://localhost:9000/admin/) · [API](http://localhost:9000/api/cats/)

Для входа зарегистрируйтесь в интерфейсе. Администратора можно создать командой `docker compose exec backend python manage.py createsuperuser`.

При запуске бэкенд выполняет миграции и собирает статику. Контейнер frontend копирует сборку React в общий том static и завершается с кодом 0. Nginx обслуживает статику и фотографии из тома media. База хранится в pg_data. Для остановки используйте `docker compose stop`.

## Проверки

Для разработки в отдельном виртуальном окружении установите `python -m pip install pre-commit==4.5.1` и выполните `pre-commit install` в корне репозитория. Перед коммитом Ruff форматирует изменённые Python-файлы в `backend` и `ci`, затем Ruff и pycodestyle проверяют код. Если форматирование изменило файлы, проверьте изменения и добавьте их в Git повторно. Для проверки всех файлов выполните `pre-commit run --all-files`.

```sh
docker compose exec backend python manage.py test
docker compose run --rm --no-deps -e USE_SQLITE=True backend python manage.py test
docker compose exec gateway nginx -t
docker build --target build -t kittygram_frontend_tests frontend
docker run --rm -e CI=true kittygram_frontend_tests npm test -- --watchAll=false --runInBand
```

При отправке изменений в любую ветку GitHub Actions запускает Ruff, pycodestyle, тесты Django и проверки структуры репозитория на Python 3.10, 3.11 и 3.12. Параллельно проходят тесты React. Эти проверки можно запустить и вручную. Только после отправки изменений в `main` и успешного прохождения тестов workflow собирает три образа и проверяет временный запуск приложения с загрузкой фотографии.

Для отправки образов в Docker Hub задайте в GitHub Actions Secrets переменные `DOCKER_USERNAME` и `DOCKER_PASSWORD` (токен с правом записи). Для уведомления после публикации нужны `TELEGRAM_TOKEN` и `TELEGRAM_TO`. Без соответствующих секретов внешние действия пропускаются.

## Развёртывание

Установите Docker Engine с плагином Compose на сервере. Скопируйте туда `docker-compose.production.yml` и `.env.example`. В их каталоге создайте `.env` командой `cp .env.example .env`, если файла ещё нет. Заполните его по таблице выше, добавьте `DOCKER_USERNAME=reypunta`, допишите домен в `ALLOWED_HOSTS` и задайте полный HTTPS-адрес в `CSRF_TRUSTED_ORIGINS`. Для конкретной версии задайте `IMAGE_TAG` равным SHA коммита. По умолчанию используется `latest`.

```sh
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d
```

На внешнем Nginx направьте запросы домена Kittygram на `127.0.0.1:9000`, а домена Taski на `127.0.0.1:8000`. Для Kittygram в блоке `server` укажите `server_tokens off;` и `client_max_body_size 12m;`, в `location /` передайте `proxy_set_header Host $http_host;`. Настройте HTTPS для обоих доменов.

Для полной проверки из корня проекта через `python -m pytest` установите зависимости из backend/requirements.txt, экспортируйте переменные окружения и внесите в tests.yml оба публичных HTTPS-адреса и логин Docker Hub. Локальные адреса предназначены только для работы на своём компьютере.
