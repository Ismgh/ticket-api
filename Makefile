.PHONY: install run test lint format help

help:
	@echo "Available commands:"
	@echo "  make install   Install dependencies"
	@echo "  make run       Start the API server (http://localhost:8000)"
	@echo "  make test      Run tests with coverage report"
	@echo "  make lint      Run ruff linter"
	@echo "  make format    Auto-fix lint issues with ruff"

install:
	pip3 install -r requirements.txt

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest

lint:
	ruff check app tests

format:
	ruff check --fix app tests
