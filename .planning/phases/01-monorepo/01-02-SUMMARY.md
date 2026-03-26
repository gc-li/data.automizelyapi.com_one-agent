---
phase: 01-monorepo
plan: "02"
subsystem: configuration
tags: [config, deployment, makefile, dockerfile, shell-scripts, logging, newrelic]
dependency_graph:
  requires: [01-01]
  provides: [conf-env-configs, cmd-scripts, makefile, dockerfile]
  affects: [apps/gateway, CI/CD pipeline]
tech_stack:
  added: []
  patterns: [multi-env-yaml-config, gunicorn-launcher, adk-dev-server, poetry-makefile]
key_files:
  created:
    - conf/env/local.yaml.example
    - conf/env/testing.yaml
    - conf/env/staging.yaml
    - conf/env/production.yaml
    - conf/logging.conf
    - conf/newrelic.ini
    - cmd/run_server.sh
    - cmd/run_adk.sh
    - Makefile
    - Dockerfile
  modified: []
decisions:
  - "Dockerfile retains python-3.10 base image to match existing CI infrastructure; codebase targets Python 3.11+"
  - "cmd/run_server.sh uses conditional .env sourcing ([ -f .env ] &&) instead of hard require, allowing local runs without .env file"
metrics:
  duration: "155s"
  completed_date: "2026-03-26"
  tasks_completed: 2
  files_created: 10
  files_modified: 0
---

# Phase 01 Plan 02: Configuration Files, Scripts, and Build Tooling Summary

**One-liner:** Multi-environment YAML configs, shell launchers, Makefile with monorepo targets, and Dockerfile adapted from feed-copilot for the one-agent monorepo.

## Tasks Completed

| Task | Description | Commit |
|------|-------------|--------|
| 1 | conf/ config files and cmd/ scripts | af4d5e2 |
| 2 | Makefile and Dockerfile | b7fd4f3 |

## What Was Built

### conf/ directory

- **conf/env/local.yaml.example** — Template with all 7 required env vars (`LLM_GATEWAY_BASE_URL`, `LLM_GATEWAY_API_KEY`, `SESSION_SERVICE_URL`, `PGVECTOR_DATABASE_URL`, `LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`) plus optional fields and legacy business service domains
- **conf/env/testing.yaml** — Testing environment with `aftership-test` GCS project and `.as-in.io` internal domains
- **conf/env/staging.yaml** — Staging environment with `aftership-production` GCS project and `.as-in.com` staging domains
- **conf/env/production.yaml** — Production environment with production GCS project and production domains
- **conf/logging.conf** — Python logging config with `one-agent.access` and `one-agent.error` loggers (adapted from feed-copilot-python)
- **conf/newrelic.ini** — APM config with `data.automizelyapi.com_one-agent` base app name and environment-specific suffixes

### cmd/ scripts (both executable)

- **cmd/run_server.sh** — Gunicorn launcher for `apps.gateway.one_agent_gateway.main:app` with `--config ./apps/gateway/one_agent_gateway/configs/gunicorn.py`
- **cmd/run_adk.sh** — ADK dev server launcher running `adk web apps/` with configurable port

### Makefile

All required targets: `install`, `install-no-dev`, `pre-commit`, `lint`, `typecheck`, `lint-fix`, `test`, `test-cov`, `run`, `run-adk`, `run-dev`, `docker-setup`, `docker-teardown`, `deploy-image`, `docker-build`, `docker-run`

Key monorepo-specific targets:
- `lint`: `ruff check packages/ apps/` + `ruff format --check packages/ apps/`
- `typecheck`: `mypy packages/ apps/`
- `test`: `pytest tests/ -v`
- `run-dev`: `uvicorn apps.gateway.one_agent_gateway.main:app --reload`

### Dockerfile

Uses `asia-east1-docker.pkg.dev/aftership-admin/ci-artifacts/python-onbuild:python-3.10` base image, runs `make deploy-image`, installs Google Cloud SDK, exposes port 9080, CMD delegates to `sh ./cmd/run_server.sh`.

## Decisions Made

1. **Dockerfile python-3.10 base image** — Kept matching CI infrastructure, noted discrepancy with Python 3.11+ requirement in a comment. Infrastructure base image upgrade is separate concern.
2. **Conditional .env sourcing** — Changed from hard `source ./.env` (which fails if file missing) to `[ -f ./.env ] && . ./.env` for safer local developer experience. Same change applied to run_adk.sh.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Conditional .env sourcing in shell scripts**
- **Found during:** Task 1
- **Issue:** Reference `run_server.sh` uses `. ./.env` which fails with "No such file or directory" if `.env` doesn't exist. Plan's provided script template already used conditional sourcing (`[ -f ./.env ] && . ./.env`), which was applied.
- **Fix:** Used conditional sourcing from the plan's own template (not reference)
- **Files modified:** cmd/run_server.sh, cmd/run_adk.sh
- **Commit:** af4d5e2

## Known Stubs

None — all config files are templates/operational files with no UI rendering or data stubs.

## Self-Check: PASSED
