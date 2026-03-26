# Phase 5: apps/gateway 公共 HTTP 入口 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-26
**Phase:** 05-apps-gateway-http
**Mode:** --auto (all choices auto-selected)
**Areas discussed:** App Startup, CORS, Request Logging, Startup Log, Router Registration

---

## App Startup

| Option | Description | Selected |
|--------|-------------|----------|
| Gunicorn `on_starting` hook | Mirrors old code pattern — MIGRATE_ADAPT. `def on_starting(server)` in gunicorn.py calls init_newrelic() + init_dependents() | ✓ |
| FastAPI `@app.on_event("startup")` | Alternative approach; does not run before workers fork | |

**Auto-selected:** "Gunicorn on_starting hook" (recommended default — mirrors old code)
**Notes:** init_dependents() uses try/except degradation (D-19 pattern from Phase 2)

---

## CORS Middleware

| Option | Description | Selected |
|--------|-------------|----------|
| `allow_origins=["*"]` (wildcard) | Simple, permissive — appropriate for internal API backend protected by Kong | ✓ |
| Specific origin whitelist | Tighter security but requires env-specific config | |

**Auto-selected:** "allow_origins=['*'], allow_methods=['*'], allow_headers=['*']" (recommended for internal API)
**Notes:** Production security tightening delegated to Kong API Gateway (Out of Scope)

---

## Request Logging Middleware

| Option | Description | Selected |
|--------|-------------|----------|
| `BaseHTTPMiddleware` with LogUtil | Logs method + path + status_code + elapsed_ms using existing LogUtil | ✓ |
| Starlette `access_log=True` in uvicorn | Built-in access log, less control over format | |
| No custom middleware | Rely on gunicorn/uvicorn default logging | |

**Auto-selected:** "BaseHTTPMiddleware with LogUtil" (recommended — consistent with project logging patterns)
**Notes:** Placed in apps/gateway/middleware/logging.py for clean separation

---

## Startup Log Content

| Option | Description | Selected |
|--------|-------------|----------|
| Core infrastructure config only | APP_ENV, GCS_PROJECT, GCS_BUCKET, LLM_GATEWAY_BASE_URL | ✓ |
| Full config (all services) | Includes sub-agent URLs — gateway doesn't own these | |

**Auto-selected:** "Core infrastructure values only" (recommended — gateway only logs what it owns)
**Notes:** Sub-agent configs logged by their own startup in Phase 6

---

## Router Registration (Phase 5 scope)

| Option | Description | Selected |
|--------|-------------|----------|
| health_router only | Register `agent_framework.routers.health_router.router` — satisfies SC-2 (GET /v1/whoami) | ✓ |
| health_router + feed-copilot stub | Pre-register feed-copilot before Phase 6 builds it | |

**Auto-selected:** "health_router only" (recommended — feed-copilot router belongs to Phase 6)
**Notes:** Phase 5 main.py includes comment placeholder for Phase 6 feed-copilot route registration

---

## Claude's Discretion

- middleware/ directory structure (logging.py + __init__.py vs merged into main.py)
- gunicorn.py comment density
- gateway/__init__.py export contents

## Deferred Ideas

- Feed Copilot route registration — Phase 6
- Rate limiting / Auth middleware — Kong API Gateway (Out of Scope)
- CORS origin whitelist tightening — production ops concern
