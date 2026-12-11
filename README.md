
# opr1_20261211_final

## Сервисы

### ToDo Service

Сервис управления списком задач.

- POST /items — создание задачи.
- GET /items — получение списка задач.
- GET /items/{item_id} — получение задачи.
- PUT /items/{item_id} — обновление задачи.
- DELETE /items/{item_id} — удаление задачи.

Документация: http://localhost:8000/docs

### Short URL Service

Сервис сокращения длинных URL.

- POST /shorten — создание короткой ссылки.
- GET /{short_id} — перенаправление.
- GET /stats/{short_id} — информация о ссылке.

Документация: http://localhost:8001/docs

## Технологии

- Python 3.13
- FastAPI
- Uvicorn
- Pydantic
- SQLite
- Docker
- Docker Compose
- pytest

## Структура проекта

    opr1_20261211_final/
    ├── todo_app/
    │   ├── todo_app.py
    │   ├── requirements.txt
    │   ├── Dockerfile
    │   └── .dockerignore
    ├── shorturl_app/
    │   ├── shorturl_app.py
    │   ├── requirements.txt
    │   ├── Dockerfile
    │   └── .dockerignore
    ├── docker-compose.yml
    ├── requirements-dev.txt
    ├── .gitignore
    └── README.md

## Клонирование репозитория

```bash
git clone https://github.com/brdwlt/opr1_20261211_final.git
cd opr1_20261211_final
```

## Локальный запуск без Docker

Создание виртуального окружения:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Запуск ToDo Service:

```bash
python -m uvicorn todo_app.main:app --port 8000
```

Запуск Short URL Service в отдельном терминале
из корня проекта:

```bash
source .venv/bin/activate
python -m uvicorn shorturl_app.main:app --port 8001
```

## Запуск тестов

```bash
source .venv/bin/activate
python -m pytest -v
```

## Запуск через Docker Compose

Создание именованных томов:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

Сборка и запуск:

```bash
docker compose up -d --build
```

Проверка:

```bash
docker compose ps
docker compose logs
```

Остановка и удаление контейнеров:

```bash
docker compose down
```

## Запуск через docker run

Сборка образов:

```bash
docker build -t todo-service:local ./todo_app
docker build -t shorturl-service:local ./shorturl_app
```

Создание томов:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

Запуск контейнеров:

```bash
docker run -d --name todo-service --network fastapi_network -p 127.0.0.1:8000:80 -v todo_data:/app/data todo-service:local
```

```bash
docker run -d --name shorturl-service --network fastapi_network -p 127.0.0.1:8001:80 -v shorturl_data:/app/data -e BASE_URL=http://localhost:8001 shorturl-service:local
```

## Запуск опубликованных образов

Создать именованные тома:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

Создать локальный файл конфигурации:

```bash
touch .env
```

Указать логин владельца опубликованных образов
в переменной DOCKERHUB_USERNAME внутри файла .env.

Загрузить и запустить образы:

```bash
docker compose -f docker-compose.hub.yml pull
docker compose -f docker-compose.hub.yml up -d
```

## Примеры API-запросов

Создание задачи:

```bash
curl -X POST http://localhost:8000/items -H 'Content-Type: application/json' d '{"title":"Learn Docker"}'
```

Получение списка задач:

```bash
curl http://localhost:8000/items
```

Создание короткой ссылки:

```bash
curl -X POST http://localhost:8001/shorten -H 'Content-Type: application/json' -d '{"url":"https://example.com/"}'
```

Получение информации о ссылке:

```bash
curl http://localhost:8001/stats/SHORT_ID
```

Проверка перенаправления:

```bash
curl -i http://localhost:8001/SHORT_ID
```

Замените SHORT_ID на идентификатор,
полученный в ответе POST /shorten.

## Хранение данных

Каждый микросервис использует собственную SQLite-базу.

- todo_data — /app/data/todo.db
- shorturl_data — /app/data/shorturl.db

Тома существуют независимо от контейнеров.
При повторном создании контейнеров используются ранее сохранённые данные.

Проверка:

1. Создать задачу и короткую ссылку.
2. Выполнить docker compose down.
3. Выполнить docker compose up -d.
4. Повторно запросить созданные объекты.

## Очистка данных

Внимание: удаление томов уничтожает базы данных.

```bash
docker compose down
docker volume rm todo_data shorturl_data
```

Для последующего запуска необходимо заново создать именованные тома.

## Docker Hub

- https://hub.docker.com/r/brdwlt/todo-service
- https://hub.docker.com/r/brdwlt/shorturl-service

