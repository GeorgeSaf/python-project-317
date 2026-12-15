PORT ?= 8000

.PHONY: setup install build build-css dev start render-start lint test migrate reset-db

setup: install build-css migrate

install:
	uv sync
	npm ci

build: install build-css

build-css:
	npm run build:css

dev:
	uv run fastapi dev --port $(PORT)

start:
	uv run fastapi run --port $(PORT) --workers 4

render-start: migrate
	uv run fastapi run --port $(PORT)

lint:
	uv run ruff check .

test:
	uv run pytest -vv

migrate:
	uv run alembic upgrade head

reset-db:
	uv run alembic downgrade base
	uv run alembic upgrade head
