.PHONY: help dev build-dev up-dev down logs clean test

help:
	@echo "Vietnamese RAG Chatbot - Docker Commands"
	@echo "=========================================="
	@echo ""
	@echo "Development Commands:"
	@echo "  make dev          - Start development environment"
	@echo "  make build-dev    - Build development images"
	@echo "  make up-dev       - Start development containers"
	@echo "  make logs-dev     - View development logs"
	@echo ""
	@echo "Common Commands:"
	@echo "  make down         - Stop all containers"
	@echo "  make clean        - Remove containers, volumes, and images"
	@echo "  make logs         - View all logs"
	@echo "  make restart      - Restart all containers"
	@echo ""

# Development
dev: build-dev up-dev

build-dev:
	@echo "Building development images..."
	docker-compose -f docker-compose.yml build

up-dev:
	@echo "Starting development containers..."
	docker-compose -f docker-compose.yml up -d
	@echo ""
	@echo "✅ Development environment started!"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo "Frontend: http://localhost:3000"
	@echo ""
	@echo "View logs: make logs-dev"

logs-dev:
	docker-compose -f docker-compose.yml logs -f

# Common
down:
	@echo "Stopping all containers..."
	docker-compose -f docker-compose.yml down || true
	docker-compose -f docker-compose.prod.yml down || true
	@echo "✅ All containers stopped"

logs:
	docker-compose -f docker-compose.yml logs -f

restart:
	@echo "Restarting containers..."
	docker-compose -f docker-compose.yml restart
	@echo "✅ Containers restarted"

clean:
	@echo "⚠️  This will remove all containers, volumes, and images!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose -f docker-compose.yml down -v --rmi all; \
		docker-compose -f docker-compose.prod.yml down -v --rmi all; \
		echo "✅ Cleanup complete"; \
	fi

# Backend specific
backend-shell:
	docker exec -it rag-chatbot-backend-dev /bin/bash

backend-logs:
	docker logs -f rag-chatbot-backend-dev

# Frontend specific
frontend-shell:
	docker exec -it rag-chatbot-frontend-dev /bin/sh

frontend-logs:
	docker logs -f rag-chatbot-frontend-dev

# Database
init-db:
	docker exec -it rag-chatbot-backend-dev python scripts/init_db.py

build-vector-db:
	docker exec -it rag-chatbot-backend-dev python scripts/build_vector_db.py

# Testing
test:
	docker exec -it rag-chatbot-backend-dev pytest tests/ -v

test-watch:
	docker exec -it rag-chatbot-backend-dev pytest tests/ -v --watch

# Health check
health:
	@echo "Checking backend health..."
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Backend not responding"
	@echo ""
	@echo "Checking frontend health..."
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend: OK" || echo "Frontend: Not responding"

# Development helpers
backend-restart:
	docker restart rag-chatbot-backend-dev

frontend-restart:
	docker restart rag-chatbot-frontend-dev

# Install dependencies
backend-install:
	docker exec -it rag-chatbot-backend-dev pip install -r requirements.txt

frontend-install:
	docker exec -it rag-chatbot-frontend-dev npm install

# View real-time logs
logs-backend:
	docker logs -f --tail=100 rag-chatbot-backend-dev

logs-frontend:
	docker logs -f --tail=100 rag-chatbot-frontend-dev

# Reset everything (careful!)
reset:
	@echo "⚠️  This will remove all data including vector database!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		make down; \
		docker volume rm vietnamese-rag-chatbot_backend-vector-db || true; \
		docker volume rm vietnamese-rag-chatbot_backend-db || true; \
		docker volume rm vietnamese-rag-chatbot_frontend-next || true; \
		make dev; \
	fi