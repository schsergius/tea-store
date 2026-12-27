.PHONY: up down build test seed lint frontend-build frontend-dev

COMPOSE ?= docker compose

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f --tail=100

ps:
	$(COMPOSE) ps

# Бэкенд
test-backend:
	cd backend && python -m pytest tests/ -v

seed:
	cd backend && DATABASE_URL=${DATABASE_URL} python -m app.seed

# Фронтенд
frontend-build:
	cd frontend && npm ci && npm run build

frontend-dev:
	cd frontend && npm run dev

# Тесты всего проекта
test: test-backend

# Резервная копия БД
backup:
	bash scripts/backup.sh

# Вспомогательно
shell-backend:
	$(COMPOSE) exec backend bash

shell-db:
	$(COMPOSE) exec db psql -U $$POSTGRES_USER -d $$POSTGRES_DB
