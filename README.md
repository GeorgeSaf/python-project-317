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
DATABASE_URL will be configured when PostgreSQL is added.

## Live application

[Page Analyzer on Render](https://python-project-317-c5um.onrender.com)

[API documentation](https://python-project-317-c5um.onrender.com/docs)
