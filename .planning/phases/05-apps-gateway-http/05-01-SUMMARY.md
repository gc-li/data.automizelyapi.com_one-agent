---
phase: 05-apps-gateway-http
plan: 01
subsystem: infra
tags: [gateway, gunicorn, newrelic, gcp, starlette, middleware, python]

# Dependency graph
requires:
  - phase: 02-packages-core
    provides: core.configs.config_center (load_config, write_gcp_sa_credentials), core.constants.constant (COMMAND_GCLOUD_SDK_LOGIN_SA, ENV_NEW_RELIC_LICENSE_KEY, ENV_NEWRELIC_CONFIG_PATH, PATH_NEWRELIC_CONFIG), core.utils.log (LogUtil)
provides:
  - gateway.initialize: init_newrelic() and init_dependents() for process startup
  - gateway.middleware.RequestLoggingMiddleware: Starlette middleware logging method/path/status_code/elapsed_ms
  - gateway.configs.gunicorn: Gunicorn production config with on_starting hook
affects: [05-apps-gateway-http plan 02 (main.py imports all three modules)]

# Tech tracking
tech-stack:
  added: [newrelic, gunicorn, uvicorn.workers.UvicornWorker, starlette BaseHTTPMiddleware]
  patterns: [graceful degradation — exceptions in init_dependents() logged not raised, on_starting hook for server startup initialization]

key-files:
  created:
    - apps/gateway/initialize.py
    - apps/gateway/middleware/__init__.py
    - apps/gateway/middleware/logging.py
    - apps/gateway/configs/__init__.py
    - apps/gateway/configs/gunicorn.py
  modified: []

key-decisions:
  - "init_dependents() wraps all operations in try/except — failures logged not raised (D-03 graceful degradation)"
  - "RequestLoggingMiddleware uses time.perf_counter() for sub-millisecond resolution elapsed_ms"
  - "gunicorn.py proc_name set to one-agent-gateway (was data.automizelyapi.com_feed-copilot-python)"
  - "All import paths updated from old app.*/ configs.*/ constants.*/ utils.* to core.* monorepo paths"

patterns-established:
  - "Startup hooks: on_starting() in gunicorn.py calls init_newrelic() then init_dependents() before workers fork"
  - "Graceful degradation: infrastructure init failures are caught and logged, never propagated to crash the server"

requirements-completed: [GW-02, GW-03, GW-04]

# Metrics
duration: 8min
completed: 2026-03-26
---

# Phase 05 Plan 01: Gateway Support Modules Summary

**Gunicorn+Starlette production support modules: NewRelic/GCP init hooks, request logging middleware with elapsed_ms, and gunicorn config wired to gateway.initialize**

## Performance

- **Duration:** 8 min
- **Started:** 2026-03-26T10:49:59Z
- **Completed:** 2026-03-26T10:57:19Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- `gateway.initialize` with init_newrelic() (reads NEW_RELIC_LICENSE_KEY env var) and init_dependents() (loads config center, writes GCP SA credentials, activates gcloud — failures logged not raised)
- `gateway.middleware.RequestLoggingMiddleware` (BaseHTTPMiddleware subclass) logging method, path, status_code, elapsed_ms per request using LogUtil.info()
- `gateway.configs.gunicorn` Gunicorn production config with on_starting hook, proc_name="one-agent-gateway", workers=2, timeout=600, graceful_timeout=300

## Task Commits

Each task was committed atomically:

1. **Task 1: Create initialize.py** - `3da738f` (feat)
2. **Task 2: Create middleware package with RequestLoggingMiddleware** - `a39fbc5` (feat)
3. **Task 3: Create Gunicorn production config with on_starting hook** - `a20b7a9` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created/Modified

- `apps/gateway/initialize.py` - init_newrelic() and init_dependents() with core.* import paths
- `apps/gateway/middleware/logging.py` - RequestLoggingMiddleware class
- `apps/gateway/middleware/__init__.py` - re-exports RequestLoggingMiddleware as public API
- `apps/gateway/configs/__init__.py` - configs package marker
- `apps/gateway/configs/gunicorn.py` - Gunicorn production config with on_starting hook

## Decisions Made

- All imports updated to core.* paths (was configs.*, constants.*, utils.*)
- sys.path.append removed (not needed in monorepo)
- proc_name set to "one-agent-gateway" (updated from old single-repo name)
- Verbose per-option comments in gunicorn.py stripped to brief inline comments

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None. Config center import warning ("Config center unavailable, using empty config") is expected in local dev without network — this is the D-19 lazy import pattern established in Phase 02.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All three modules importable: `from gateway.initialize import init_newrelic, init_dependents`, `from gateway.middleware import RequestLoggingMiddleware`
- Plan 02 (main.py) can now import these modules to build the FastAPI app with middleware and startup hooks
- No blockers

---
*Phase: 05-apps-gateway-http*
*Completed: 2026-03-26*

## Self-Check: PASSED

- FOUND: apps/gateway/initialize.py
- FOUND: apps/gateway/middleware/logging.py
- FOUND: apps/gateway/middleware/__init__.py
- FOUND: apps/gateway/configs/__init__.py
- FOUND: apps/gateway/configs/gunicorn.py
- FOUND commit: 3da738f (Task 1)
- FOUND commit: a39fbc5 (Task 2)
- FOUND commit: a20b7a9 (Task 3)
