---
phase: 03-packages-agent-framework-adk
plan: "03"
subsystem: api
tags: [fastapi, adk, agent-framework, routers, factory-pattern]

# Dependency graph
requires:
  - phase: 03-01
    provides: RouteExceptionHandler, handlers/exception_handler.py
  - phase: 03-02
    provides: ChatService, SessionService, FeedbackService, create_adk_agent
  - phase: 02-packages-core
    provides: StandardResponse, Meta, HTTP_STATUS_CODE_MSG, HTTP_STATUS_CODE_TYPE

provides:
  - create_chat_router(prefix, agent, feature_verify_fn) factory — APIRouter with {prefix}/chat
  - create_session_router(prefix, app_name, feature_verify_fn) factory — APIRouter with {prefix}/sessions and {prefix}/sessions/{session_id}/events
  - create_feedback_router(prefix, feature_verify_fn) factory — APIRouter with {prefix}/feedback
  - health_router — fixed GET /v1/whoami returning StandardResponse
  - agent_framework package __init__.py with full public API exports

affects:
  - 04-tools-common
  - 05-gateway
  - 06-feed-copilot

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Router factory pattern — parameterized factory functions (create_*_router) instead of module-level singletons
    - Closure-based route registration — endpoint handlers defined inside factory, capturing prefix/agent/app_name via closure
    - RouteExceptionHandler applied via router.route_class on all factory routers

key-files:
  created:
    - packages/agent_framework/routers/__init__.py
    - packages/agent_framework/routers/chat_router.py
    - packages/agent_framework/routers/session_router.py
    - packages/agent_framework/routers/feedback_router.py
    - packages/agent_framework/routers/health_router.py
  modified:
    - packages/agent_framework/__init__.py

key-decisions:
  - "Router factories use direct prefix in route path (not APIRouter prefix= kwarg) to produce exact absolute paths like /feed-copilot/admin/v1/chat"
  - "health_router is a module-level singleton (no factory needed) — /v1/whoami path is fixed and shared across all Sub Agents"
  - "Package __init__.py uses direct eager imports (not lazy __getattr__) — all dependencies available in venv"

patterns-established:
  - "Router factory pattern: def create_X_router(prefix, ...) -> APIRouter; router.route_class = RouteExceptionHandler; @router.post(f'{prefix}/X')"
  - "Double-brace escaping in f-strings for path parameters: f'{prefix}/sessions/{{session_id}}/events'"

requirements-completed: [FWRK-08, FWRK-09, FWRK-10, FWRK-11]

# Metrics
duration: 2min
completed: 2026-03-26
---

# Phase 03 Plan 03: Router Factories and Package Exports Summary

**Parameterized router factory functions (create_chat_router, create_session_router, create_feedback_router) and health_router, plus full agent_framework package __init__.py public API exports — completes Phase 03**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-26T09:49:28Z
- **Completed:** 2026-03-26T09:51:39Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments

- Created 4 router modules: chat, session, feedback (factory functions) and health (singleton router with fixed /v1/whoami)
- All router factories accept `prefix: str` parameter — no hardcoded /feed-copilot/ paths anywhere in agent_framework
- All factory routers set `route_class = RouteExceptionHandler` per D-10
- Updated package `__init__.py` to export all 10 public API symbols, enabling clean `from agent_framework import create_agent` imports
- All 5 Phase 3 success criteria verified (SC-1 through SC-5 pass)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create router factory functions** - `2abb23c` (feat)
2. **Task 2: Update package __init__.py exports and run full validation** - `bee1aba` (feat)

**Plan metadata:** (docs commit — to be created)

## Files Created/Modified

- `packages/agent_framework/routers/__init__.py` - Empty package marker
- `packages/agent_framework/routers/chat_router.py` - create_chat_router factory, {prefix}/chat POST endpoint
- `packages/agent_framework/routers/session_router.py` - create_session_router factory, {prefix}/sessions GET and {prefix}/sessions/{session_id}/events GET
- `packages/agent_framework/routers/feedback_router.py` - create_feedback_router factory, {prefix}/feedback POST endpoint
- `packages/agent_framework/routers/health_router.py` - Module-level router with fixed GET /v1/whoami
- `packages/agent_framework/__init__.py` - Full public API exports: create_agent, create_adk_agent, ChatService, SessionService, FeedbackService, create_chat_router, create_session_router, create_feedback_router, CustomGemini, load_agent_prompt

## Decisions Made

- Router factories use direct prefix in route path (not `APIRouter(prefix=prefix)`) to produce exact absolute paths like `/feed-copilot/admin/v1/chat` — consistent with how old code registered routes
- health_router is a module-level singleton — no factory needed since /v1/whoami is fixed and shared across all Sub Agents
- Package `__init__.py` uses direct eager imports (not lazy `__getattr__`) — all dependencies available in venv and no circular import issues observed

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None. The Python interpreter required `./.venv/bin/python` instead of bare `python` (system Python 3.9.6 vs project venv Python 3.12), but this is expected in this monorepo setup.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 03 (packages-agent-framework-adk) is fully complete — all 3 plans done
- Router factories ready for use by apps/gateway (Phase 05) and apps/feed-copilot (Phase 06)
- Sub Agents call `create_chat_router("/feed-copilot/admin/v1", adk_agent)` to get a ready-to-include APIRouter
- Phase 04 (tools-common) can proceed independently

---
*Phase: 03-packages-agent-framework-adk*
*Completed: 2026-03-26*

## Self-Check: PASSED

- FOUND: packages/agent_framework/routers/chat_router.py
- FOUND: packages/agent_framework/routers/session_router.py
- FOUND: packages/agent_framework/routers/feedback_router.py
- FOUND: packages/agent_framework/routers/health_router.py
- FOUND: packages/agent_framework/__init__.py
- FOUND commit: 2abb23c (Task 1)
- FOUND commit: bee1aba (Task 2)
