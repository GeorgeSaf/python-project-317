# Анализатор страниц на FastAPI

[![hexlet-check](https://github.com/GeorgeSaf/python-project-317/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/GeorgeSaf/python-project-317/actions)

Создадите полноценное веб-приложение, которое выполняет запросы по сети и сохраняет данные в базу. Настроите CI и выполните деплой.

Учебный проект Хекслета: https://ru.hexlet.io/programs/python
Как это должно работать: https://files.hexlet.app/a/vfyo3a

## Стек

- Python

## Установка

<!-- Опишите установку: клонирование, зависимости, переменные окружения -->

```bash
git clone https://github.com/GeorgeSaf/python-project-317.git
cd python-project-317
```

## Использование

<!-- Добавьте примеры запуска и запись asciinema — именно это смотрит работодатель -->

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.

</details>

## О Хекслете

[Хекслет](https://ru.hexlet.io/) — школа программирования: авторские программы обучения с практикой, поддержкой наставников и реальными проектами, которые остаются в резюме. Этот репозиторий — один из таких проектов.



## Local development (FastAPI)

Python 3.14, uv and make are required.

```bash
uv sync
make dev
```

Open http://127.0.0.1:8000

### Commands

```bash
make setup
make install
make dev
make start
make lint
make test
make build
make render-start
uv run ruff check .
uv run pytest -vv
```

Set SECRET_KEY in .env or in environment variables.
Подключение к PostgreSQL настраивается через переменную `DATABASE_URL`.

## Live application

[Page Analyzer on Render](https://python-project-317-c5um.onrender.com)

[API documentation](https://python-project-317-c5um.onrender.com/docs)

## Работа с базой данных

Приложение использует PostgreSQL для хранения сайтов, SQLModel для работы с моделями, asyncpg для асинхронного подключения и Alembic для управления миграциями.

### Настройка окружения

В файле `.env` необходимо указать переменные:

- `SECRET_KEY` — секретный ключ приложения.
- `DATABASE_URL` — строка подключения к PostgreSQL.

Пример строки подключения:

`postgresql://user:password@127.0.0.1:5432/page_analyzer`

### Локальный запуск

```bash
make setup
make lint
make test
make dev PORT=8765
```

### Основные маршруты

- `GET /` — главная страница с формой.
- `POST /urls` — проверка и сохранение адреса сайта.
- `GET /urls` — список добавленных сайтов.
- `GET /urls/{url_id}` — карточка конкретного сайта.

При добавлении адреса сохраняются только протокол и домен. Путь и параметры запроса отбрасываются.

Если сайт уже существует в базе, приложение перенаправляет пользователя на его карточку без создания дубликата.

### Работа с миграциями

```bash
make migrate
```

Миграции создаются и применяются с помощью Alembic.

### Развёртывание на Render

Для работы приложения необходимо настроить переменные окружения `SECRET_KEY` и `DATABASE_URL`.

Перед запуском приложения автоматически применяются миграции базы данных.
