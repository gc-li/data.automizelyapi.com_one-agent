---
phase: 03-packages-agent-framework-adk
plan: 02
subsystem: api
tags: [google-adk, ag-ui, langfuse, fastapi, sse, newrelic, adk-session-client]

# Dependency graph
requires:
  - phase: 03-01
    provides: "agent_framework foundation — configs (langfuse, config, prompt_loader), models (CustomGemini), plugins (LlmCostHeadersPlugin), handlers (RouteExceptionHandler)"
  - phase: 02-packages-core
    provides: "core.constants.constant, core.constants.http_code, core.exceptions.business_error_exception, core.schemas.request, core.schemas.response, core.utils.context, core.utils.log"
provides:
  - "create_agent() factory in agent_framework.handlers.agent_factory — returns bare LlmAgent with no business logic"
  - "create_adk_agent() in agent_framework.services.chat_service — wraps LlmAgent into ADKAgent with App and HttpSessionService"
  - "ChatService.do_service() — injectable feature_verify_fn, accepts ADKAgent parameter, streams SSE via ag_ui_adk"
  - "SessionService.list_sessions() and get_session_events() — parameterized app_name, no hardcoded AGENT_NAME"
  - "FeedbackService.do_service() — Langfuse score submission with graceful None degradation"
affects:
  - apps/feed-copilot
  - apps/gateway
  - 03-03-packages-agent-framework-routers

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Injectable feature verification: feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None"
    - "Lazy singleton for HttpSessionService via module-level _get_session_service()"
    - "Plugin storage on LlmAgent._framework_plugins custom attribute for ChatService pickup"
    - "Conditional Langfuse tracing: if langfuse is not None guards all span/score calls"
    - "Newrelic decorator with try/except fallback: _nr_trace = lambda f: f when import fails"

key-files:
  created:
    - packages/agent_framework/handlers/agent_factory.py
    - packages/agent_framework/services/__init__.py
    - packages/agent_framework/services/chat_service.py
    - packages/agent_framework/services/session_service.py
    - packages/agent_framework/services/feedback_service.py
  modified: []

key-decisions:
  - "agent_factory.py stores plugins as LlmAgent._framework_plugins attribute — LlmAgent has no plugins param, App() does"
  - "create_adk_agent() lives in chat_service.py not agent_factory.py — per D-03, App/ADKAgent assembly in service layer"
  - "_get_session_service() lazy singleton in chat_service module, imported by session_service (no circular dep)"
  - "session_service._process_standard_response uses resp.model_dump() not fastapi.encoders.jsonable_encoder — D-13 preserved"
  - "feedback_service._process_standard_response uses resp.model_dump() not fastapi.encoders.jsonable_encoder — D-13 preserved"

patterns-established:
  - "Sub Agent pattern: call create_agent() -> call create_adk_agent() -> pass adk_agent to ChatService.do_service()"
  - "Feature gate injection: Sub Agent router passes feature_verify_fn=lambda req: verify_feature(req) to service methods"

requirements-completed:
  - FWRK-03
  - FWRK-05
  - FWRK-06
  - FWRK-07

# Metrics
duration: 3min
completed: 2026-03-26
---

# Phase 03 Plan 02: Agent Factory and Generalized Services Summary

**Generic LlmAgent factory + ChatService with injectable feature gates + parameterized SessionService + Langfuse-optional FeedbackService — all with zero Feed Copilot specific logic**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-26T09:43:38Z
- **Completed:** 2026-03-26T09:46:41Z
- **Tasks:** 2
- **Files modified:** 5 created

## Accomplishments

- `create_agent()` factory returns bare LlmAgent with injectable tools, model, and instruction_fn — no hardcoded business logic
- `create_adk_agent()` in ChatService assembles LlmAgent into ADKAgent with App and lazy HttpSessionService singleton
- `ChatService.do_service()` accepts `feature_verify_fn` callback so Sub Agents inject their own feature gate, removing all `_verify_copilot_feature` coupling
- `SessionService` parameterized with `app_name` — no hardcoded `AGENT_NAME` constant
- `FeedbackService` guards all Langfuse calls with `if langfuse is not None` for local dev graceful degradation

## Task Commits

Each task was committed atomically:

1. **Task 1: Create agent_factory.py** - `cbd571e` (feat)
2. **Task 2: Create generalized services** - `8c656fe` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created/Modified

- `packages/agent_framework/handlers/agent_factory.py` - Generic LlmAgent factory, stores plugins as `_framework_plugins`
- `packages/agent_framework/services/__init__.py` - Empty package init
- `packages/agent_framework/services/chat_service.py` - ChatService with injectable verification, create_adk_agent(), lazy session singleton
- `packages/agent_framework/services/session_service.py` - SessionService with parameterized app_name, no AGENT_NAME dependency
- `packages/agent_framework/services/feedback_service.py` - FeedbackService with Langfuse None guard, injectable feature_verify_fn

## Decisions Made

- `_nr_trace = lambda f: f` fallback when newrelic not installed — consistent with Phase 01 graceful degradation pattern
- `resp.model_dump()` instead of `fastapi.encoders.jsonable_encoder` in both session and feedback services — preserves D-13 (no FastAPI in core; same applies to agent_framework services consistency)
- Docstring example for `app_name` uses generic "my_agent" instead of "feed_copilot" to avoid grep-detectable coupling
- `_get_session_service()` defined in `chat_service.py` and imported by `session_service.py` to avoid circular imports (session_service already imports ChatService)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None - all imports resolved cleanly. Langfuse and config_center warn in local dev (expected; graceful degradation).

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Agent factory and all three services are importable and production-ready
- Sub Agents can now: `create_agent()` → `create_adk_agent()` → mount on router → inject `feature_verify_fn`
- Ready for Phase 03-03: Routers (session and feedback routers that wire these services to FastAPI endpoints)

---
*Phase: 03-packages-agent-framework-adk*
*Completed: 2026-03-26*
