# Cloudphoto — pr14

Проект выполнен в рамках учебной практики ITIS Cloud Lab 2026–2027.

## Описание

Cloudphoto — приложение для управления фотоальбомами с использованием Yandex Cloud Object Storage.

Проект состоит из двух компонентов:

- CLI — консольная утилита для управления альбомами и фотографиями.
- HTTP Service — REST API, развёрнутый в Yandex Serverless Containers.

## Технологический стек

- Python
- Flask
- boto3
- UUIDv7
- Docker
- Terraform
- Yandex Object Storage
- Yandex Container Registry
- Yandex Serverless Containers
- Yandex Cloud DNS
- Yandex Certificate Manager

## Архитектура хранения

- `itiscl-pr14-photos` — приватный бакет для метаданных.
- `photos.pr14.itiscl.ru` — публичный бакет для фотографий с доступом по HTTPS.

## Переменные окружения

| Переменная | Назначение |
|---|---|
| META_BUCKET | Имя бакета метаданных |
| PHOTOS_BUCKET | Имя бакета фотографий |
| AWS_ACCESS_KEY_ID | Идентификатор ключа доступа |
| AWS_SECRET_ACCESS_KEY | Секретный ключ доступа |
| PUBLIC_BASE | Публичный HTTPS-адрес фотографий (для HTTP-сервиса) |

Ключи доступа не входят в состав репозитория.

## Запуск CLI

```bash
cd cli
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python cloudphoto.py --help
```

Поддерживаемые команды:

- `--add-album`
- `--list-albums`
- `--add-photo`
- `--list-photos`
- `--delete-photo`
- `--delete-album`

## Запуск HTTP-сервиса

```bash
cd service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Перед запуском необходимо настроить переменные окружения.

## REST API

| Метод | Endpoint | Описание |
|---|---|---|
| POST | /albums | Создание альбома |
| GET | /albums | Получение списка альбомов |
| POST | /albums/{id}/photos | Загрузка фотографии по URL |
| GET | /albums/{id}/photos | Получение списка фотографий |
| DELETE | /albums/{id}/photos/{photo_id} | Удаление фотографии |
| DELETE | /albums/{id} | Удаление альбома |

## Автор

Липаев Владислав, группа 11-402.

Казанский федеральный университет, ИТИС.
