# FastAPI + PostgreSQL | локальный Docker Compose demo

Два запроса помогают отличить работающий веб-сервер от доступной базы.
Если PostgreSQL остановлен, `GET /` по-прежнему отвечает 200, а `GET /db-check`
возвращает 503 без строки подключения. При успехе второй маршрут показывает версию PostgreSQL.
Используйте пример только локально.

## Что можно проверить

- `GET /` — ответ работающего FastAPI-приложения.
- `GET /db-check` — подключение через `psycopg`, SQL `SELECT version()` и JSON-ответ.
- `compose.yaml` — отдельные сервисы `app` и `db`, изолированная Docker-сеть и постоянный том PostgreSQL.
- Healthcheck базы (`pg_isready`) и приложения (локальный HTTP-запрос); `depends_on: service_healthy`.
- Конфигурация через переменные окружения; `.env` не хранится в Git и исключён из Docker build context.
- Публикация HTTP-порта только на `127.0.0.1`, а не во внешнюю сеть хоста.

## Архитектура

```text
Браузер / curl
      |
      v
127.0.0.1:8000
      |
      v
FastAPI (app container) --- Docker network ---> PostgreSQL 15 (db container)
      |                                                |
      +-- GET /                                        +-- persistent pgdata volume
      +-- GET /db-check -- psycopg --> SELECT version()
```

## Локальный запуск

Требования: установленный Docker с поддержкой Compose. Для запуска не нужны реальные рабочие данные и внешние API-ключи.

1. Создайте локальный файл настроек:

   ```bash
   cp .env.example .env
   ```

   В Windows PowerShell используйте `Copy-Item .env.example .env`. Замените демонстрационный пароль **в обоих полях** — `POSTGRES_PASSWORD` и `DATABASE_URL`, чтобы они совпадали. Никогда не используйте эти примеры как реальные производственные credentials.

2. Проверьте конфигурацию и запустите:

   ```bash
   docker compose config
   docker compose up -d --build
   docker compose ps
   ```

3. Проверьте ответы:

   ```bash
   curl http://127.0.0.1:8000/
   curl http://127.0.0.1:8000/db-check
   ```

   Первый запрос возвращает `{"message":"FastAPI app is running"}`.
   Второй при успешном подключении возвращает `status: "ok"` и строку версии PostgreSQL. Доступна документация FastAPI: [Swagger UI](http://127.0.0.1:8000/docs).

4. Остановите демонстрацию:

   ```bash
   docker compose down
   ```

   Команда `docker compose down -v` **удалит том с данными БД**. Не используйте её, если хотите сохранить данные.

## Карта исходников

| Файл | Что демонстрирует |
| --- | --- |
| [app/main.py](app/main.py) | HTTP-маршруты FastAPI и SQL-запрос через psycopg |
| [compose.yaml](compose.yaml) | Приложение, PostgreSQL, сеть, том и проверки готовности |
| [Dockerfile](Dockerfile) | Сборка Python-приложения |
| [.env.example](.env.example) | Шаблон переменных окружения без реальных секретов |
| [.dockerignore](.dockerignore) | Исключение локальной конфигурации из образа |

## Тесты и ограничения

В виртуальном окружении Python 3.12 выполните из корня проекта

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Эти проверки моделируют отсутствие настроек и отказ драйвера.
Для проверки реального соединения выполните HTTP-запросы из инструкции выше.
В проекте нет аутентификации. Версии прямых зависимостей закреплены, транзитивных — нет.

## Другие проекты и AI automation case studies

Для вакансий в области внедрения ИИ подготовлены отдельные публичные описания исследовательских и инженерных проектов. Они **не** означают публикацию исходников, завершённую независимую приёмку или промышленное внедрение:

- [Портфолио: навигация и правила доказательств](docs/portfolio/README.md)
- [AUTO-SCOUT: Python/SQLite, процесс проверки и устойчивость данных](docs/portfolio/AUTO-SCOUT.md)
- [ORION: проектирование AI-оркестрации и контроль полномочий](docs/portfolio/ORION.md)
- [MAI: исследование архитектуры LLM-агента и локальная интеграция](docs/portfolio/MAI.md)

Эти тексты представлены как **case studies**; доступные публичные исходники данного репозитория относятся только к FastAPI/PostgreSQL demo.
