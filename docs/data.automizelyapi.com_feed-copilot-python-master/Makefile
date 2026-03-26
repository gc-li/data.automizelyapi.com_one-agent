# Apply global `.env` environment file
ifneq (,$(wildcard ./.env))
    include .env
    export
endif


# Install for local
install:
	-rm -rf .venv
	pip install poetry==1.8.5
	poetry -v
	poetry env info
	poetry install -nv

# Install for deployment
install-no-dev:
	-rm -rf .venv
	pip install poetry==1.8.5
	poetry -v
	poetry env info
	poetry install --only main -nv

pre-commit:
	poetry run pre-commit install

local-run:
	cd app && poetry run uvicorn main:app --host 127.0.0.1 --port 9080 --reload

# Prepare for docker build process
docker-setup:
	apt-get update
	apt-get install -y libyaml-dev

# Clean up temporary files during the build process
docker-teardown:
	-rm -rf .pytest_cache
	apt-get clean autoclean && apt-get autoremove --yes && rm -rf /var/lib/apt/lists/*

# The steps of building docker image
deploy-image: docker-setup install-no-dev docker-teardown

# Build the docker image
docker-build:
	docker build --tag data.automizelyapi.com_feed-copilot-python .

# Run the docker image
docker-run:
	docker run -d -p 9080:9080 data.automizelyapi.com_feed-copilot-python:latest

# The steps of building jenkins image
jenkins-image: docker-setup docker-teardown
