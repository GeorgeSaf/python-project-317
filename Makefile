PORT ?= 8000

.PHONY: setup install build dev start render-start lint test

setup: install

install:
	uv sync

build: install

dev:
	uv run fastapi dev --port $(PORT)

start:
	uv run fastapi run --port $(PORT) --workers 4

render-start:
	uv run fastapi run --port $(PORT)

lint:
	uv run ruff check .

test:
	uv run pytest -vv
