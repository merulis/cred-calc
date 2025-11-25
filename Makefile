SHELL := /bin/bash

APP_NAME = cred_calc
ENTRY    = main.py
ICON     = assets/icon.ico
LEVEL 	 = DEBUG

.PHONY: help sync build rebuild run run-bin clean format lint typecheck test

# Автоматический help
help: ## Показать список команд
	@echo "Использование: make <команда>"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

sync: ## Установить зависимости (включая dev)
	uv sync --group dev

build: sync ## Собрать проект через PyInstaller
	uv run pyinstaller --clean --onefile --windowed \
		--icon $(ICON) --name $(APP_NAME) $(ENTRY)

rebuild: clean build ## Полная пересборка

run: sync ## Запустить проект из исходников
	uv run python $(ENTRY)

run-bin: ## Запустить собранный бинарник
	./dist/$(APP_NAME)

format: ## Отформатировать код (Black)
	uv run black .

lint: ## Проверить стиль кода (Ruff)
	uv run ruff check .

typecheck: ## Проверить типы (Mypy)
	uv run mypy .

test: ## Прогнать тесты (Pytest)
	uv run pytest -q --log-cli-level=$(LEVEL)

clean: ## Очистить артефакты сборки и кэши
	rm -rf build dist __pycache__ .pytest_cache .mypy_cache *.spec
