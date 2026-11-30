.PHONY: install lint format typecheck test vendor run-local up down

install:
	uv sync --all-groups

format:
	uv run ruff format src tests
	uv run ruff check --fix src tests

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests

typecheck:
	uv run mypy src --html-report reports/mypy-coverage --txt-report reports/mypy-coverage
	@cat reports/mypy-coverage/index.txt

test:
	uv run pytest

check-all: lint typecheck test

vendor:
	rm -rf vendor && mkdir -p vendor
	uv export --format requirements-txt --no-hashes --no-emit-project --no-dev -o requirements.txt
	pip download -r requirements.txt hatchling -d ./vendor


run-local:
	IN_MEMORY_BROKER=true uv run uvicorn app.main:app --reload --port 8000

up:
	docker-compose up --build -d

down:
	docker-compose down -v
