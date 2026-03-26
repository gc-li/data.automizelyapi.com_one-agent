---
phase: 02-packages-core
plan: "01"
subsystem: core
tags: [pydantic, starlette, newrelic, constants, exceptions, schemas]

requires:
  - phase: 01-monorepo
    provides: Poetry workspace with packages/core importable as `core`

provides:
  - constants/constant.py with one-agent.* logger names, dir paths, USER_RESOURCE_CONTEXT_KEY
  - constants/business_code.py with business error codes
  - constants/http_code.py with HTTP status code mappings
  - exceptions/business_error_exception.py with full exception hierarchy
  - exceptions/internal_error_exception.py with InternalErrorException
  - schemas/response.py with StandardResponse, Meta, Error
  - schemas/request.py with FeedbackRequestData
  - pyproject.toml updated with newrelic, pydantic, starlette

affects:
  - 02-packages-core (plans 02+)
  - 03-agent-framework
  - 04-tools-common
  - 05-gateway
  - 06-feed-copilot

tech-stack:
  added:
    - newrelic = ">=10.0,<11.0"
    - pydantic = ">=2.0,<3.0"
    - starlette = ">=0.45,<1.0"
  patterns:
    - "core.constants.* prefix for all shared constant imports"
    - "Leaf-dependency modules (no internal deps) built first to enable parallelism"
    - "Feed-Copilot-specific constants excluded from core (Langfuse, Dify)"

key-files:
  created:
    - packages/core/constants/__init__.py
    - packages/core/constants/constant.py
    - packages/core/constants/business_code.py
    - packages/core/constants/http_code.py
    - packages/core/exceptions/__init__.py
    - packages/core/exceptions/business_error_exception.py
    - packages/core/exceptions/internal_error_exception.py
    - packages/core/schemas/__init__.py
    - packages/core/schemas/response.py
    - packages/core/schemas/request.py
  modified:
    - packages/core/pyproject.toml

key-decisions:
  - "USER_RESOURCE_CONTEXT_KEY moved to constants/constant.py to break circular dependency (D-16)"
  - "Langfuse and Dify constants removed from core - deferred to Phase 3 and Phase 6 respectively (D-20)"
  - "schemas/dataflow.py intentionally not created - depends on FastAPI, deferred to Phase 3 (D-13)"
  - "RecommendAttributesRequestData removed from request.py - Feed Copilot-specific, deferred to Phase 6 (D-12)"

patterns-established:
  - "Import pattern: from core.constants.* import ... (not from constants.*)"
  - "Exception hierarchy: BusinessErrorException as base, domain-specific subclasses"
  - "StandardResponse[T] as generic response envelope for all API responses"

requirements-completed: [CORE-03, CORE-04, CORE-05, CORE-06, CORE-07, CORE-12]

duration: 2min
completed: 2026-03-26
---

# Phase 2 Plan 1: packages/core — Constants, Exceptions, Schemas Summary

**Leaf-dependency modules for packages/core: constants (paths, headers, logger names), business/HTTP error codes, exception hierarchy (7 classes), and Pydantic response/request schemas — all importable via `core.*` prefix**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-03-26T09:35:08Z
- **Completed:** 2026-03-26T09:37:00Z
- **Tasks:** 2
- **Files modified:** 11

## Accomplishments

- Updated packages/core/pyproject.toml with newrelic, pydantic, starlette dependencies
- Migrated and adapted 3 constants files: logger names updated to one-agent.*, DIR_BASE recalculated for monorepo layout, USER_RESOURCE_CONTEXT_KEY added, Langfuse/Dify constants removed
- Migrated 2 exception files with corrected import paths (core.constants.*), 2 schema files with FeedbackRequestData only

## Task Commits

Each task was committed atomically:

1. **Task 1: Update pyproject.toml and create constants module** - `0d26e30` (feat)
2. **Task 2: Create exceptions and schemas modules** - `0f3e3a2` (feat)

**Plan metadata:** (docs commit below)

## Files Created/Modified

- `packages/core/pyproject.toml` - Added newrelic, pydantic, starlette dependencies
- `packages/core/constants/__init__.py` - Module init
- `packages/core/constants/constant.py` - Shared constants: paths, headers, env vars, logger names, model names, keys
- `packages/core/constants/business_code.py` - Business error code integers
- `packages/core/constants/http_code.py` - HTTP status code mappings (meta_code, type, message)
- `packages/core/exceptions/__init__.py` - Module init
- `packages/core/exceptions/business_error_exception.py` - BusinessErrorException hierarchy (7 classes)
- `packages/core/exceptions/internal_error_exception.py` - InternalErrorException
- `packages/core/schemas/__init__.py` - Module init
- `packages/core/schemas/response.py` - StandardResponse[T], Meta, Error Pydantic models
- `packages/core/schemas/request.py` - FeedbackRequestData Pydantic model

## Decisions Made

- USER_RESOURCE_CONTEXT_KEY placed in constants/constant.py to avoid circular import when configs/config.py imports from core
- Langfuse constants (ENV_LANGFUSE_SECRET_KEY, ENV_LANGFUSE_PUBLIC_KEY, CC_LANGFUSE_SECRET_KEY, CC_LANGFUSE_PUBLIC_KEY) excluded per D-20 — Langfuse moves to Phase 3
- Dify constants (ENV_DIFY_RAG_WORKFLOW_KEY, CC_DIFY_RAG_WORKFLOW_KEY) excluded — business-specific, Phase 6
- schemas/dataflow.py not created — requires FastAPI dependency, deferred to Phase 3 per D-13

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All leaf constants, exceptions, and schemas importable via `core.*` prefix
- Ready for Plan 02: utils module (log, cpu, io, header, gcs utilities)
- constants/ provides all shared keys needed by utils and configs

## Self-Check: PASSED

All 11 files confirmed present on disk. Both task commits (0d26e30, 0f3e3a2) confirmed in git history.

---
*Phase: 02-packages-core*
*Completed: 2026-03-26*
