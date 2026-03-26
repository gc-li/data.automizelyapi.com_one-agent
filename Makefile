# Apply global .env environment file
ifneq (,$(wildcard ./.env))
    include .env
    export
endif

# Install all workspace dependencies
install:
	pip install poetry==1.8.5
	poetry install -nv

# Install production-only dependencies
install-no-dev:
	pip install poetry==1.8.5
	poetry install --only main -nv

# Install pre-commit hooks
pre-commit:
	poetry run pre-commit install

# Run linting (ruff check + ruff format check)
lint:
	poetry run ruff check packages/ apps/
	poetry run ruff format --check packages/ apps/

# Run type checking
typecheck:
	poetry run mypy packages/ apps/

# Auto-fix lint issues
lint-fix:
	poetry run ruff check --fix packages/ apps/
	poetry run ruff format packages/ apps/

# Run all tests
test:
	poetry run pytest tests/ -v

# Run tests with coverage
test-cov:
	poetry run pytest tests/ --cov=packages --cov=apps --cov-report=term-missing

# Start FastAPI server (production mode via Gunicorn)
run:
	bash cmd/run_server.sh

# Start ADK development server
run-adk:
	bash cmd/run_adk.sh

# Start FastAPI server in development mode (with reload)
run-dev:
	poetry run uvicorn apps.gateway.one_agent_gateway.main:app --host 127.0.0.1 --port 9080 --reload

# Prepare for docker build
docker-setup:
	apt-get update
	apt-get install -y libyaml-dev

# Clean up after docker build
docker-teardown:
	-rm -rf .pytest_cache
	apt-get clean autoclean && apt-get autoremove --yes && rm -rf /var/lib/apt/lists/*

# Full docker image build steps
deploy-image: docker-setup install-no-dev docker-teardown

# Build docker image locally
docker-build:
	docker build --tag data.automizelyapi.com_one-agent .

# Run docker image locally
docker-run:
	docker run -d -p 9080:9080 data.automizelyapi.com_one-agent:latest

.PHONY: install install-no-dev pre-commit lint typecheck lint-fix test test-cov run run-adk run-dev docker-setup docker-teardown deploy-image docker-build docker-run
