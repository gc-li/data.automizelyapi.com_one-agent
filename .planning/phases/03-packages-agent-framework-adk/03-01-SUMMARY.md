---
phase: 03-packages-agent-framework-adk
plan: 01
subsystem: infra
tags: [langfuse, google-adk, fastapi, gemini, config]

# Dependency graph
requires:
  - phase: 02-packages-core
    provides: "APP_ENV, DIFF_ENV_CONFIG, config_center_conf, LogUtil, get_request_context, http_code constants, exception classes, StandardResponse schema, get_header_context"
provides:
  - "packages/agent_framework/configs/config.py — LANGFUSE_BASE_URL, LANGFUSE_SECRET_KEY, LANGFUSE_PUBLIC_KEY, SESSION_SERVICE_URL, FEATURE_FLAG_KEY"
  - "packages/agent_framework/configs/langfuse.py — init_langfuse() with graceful degradation, langfuse singleton"
  - "packages/agent_framework/configs/prompt_loader.py — load_prompt() and load_agent_prompt() with Langfuse/local fallback"
  - "packages/agent_framework/models/custom_gemini.py — CustomGemini extending Gemini for LLM Gateway proxy"
  - "packages/agent_framework/plugins/llm_cost_headers_plugin.py — LlmCostHeadersPlugin injecting org/session headers"
  - "packages/agent_framework/handlers/exception_handler.py — RouteExceptionHandler, all exception handler functions"
affects: [03-02, 03-03, apps/feed-copilot, apps/gateway]

# Tech tracking
tech-stack:
  added: [langfuse>=3.8, google-adk>=1.20, google-genai, fastapi>=0.118, newrelic>=10.0]
  patterns:
    - "Graceful degradation: try/except around optional service initialization (Langfuse)"
    - "Singleton module-level client (langfuse = init_langfuse())"
    - "Local/non-local env branching for prompt loading"
    - "Framework config imports from core.configs.config, not redefined"

key-files:
  created:
    - packages/agent_framework/configs/__init__.py
    - packages/agent_framework/configs/config.py
    - packages/agent_framework/configs/langfuse.py
    - packages/agent_framework/configs/prompt_loader.py
    - packages/agent_framework/models/__init__.py
    - packages/agent_framework/models/custom_gemini.py
    - packages/agent_framework/plugins/__init__.py
    - packages/agent_framework/plugins/llm_cost_headers_plugin.py
    - packages/agent_framework/handlers/__init__.py
    - packages/agent_framework/handlers/exception_handler.py
  modified:
    - packages/agent_framework/pyproject.toml

key-decisions:
  - "adk-session-client is bundled inside adk-lib-python (Nexus package) — no separate dependency needed"
  - "newrelic added to agent_framework pyproject.toml since services use @newrelic.agent.function_trace()"
  - "LANGFUSE_BASE_URL uses DIFF_ENV_CONFIG.get('langfuse', {}).get('domain', '') — safe empty string when section absent"
  - "load_prompt() raises NotImplementedError in local env — callers must use load_agent_prompt() with explicit path"

patterns-established:
  - "Graceful degradation pattern: init_langfuse() returns None on failure instead of crashing"
  - "Framework config only defines infrastructure (Langfuse, session, feature flags) — no business URLs"
  - "All agent_framework modules import from core.* — no old-path imports"

requirements-completed: [FWRK-01, FWRK-02, FWRK-04, FWRK-12, FWRK-13, FWRK-14, FWRK-15]

# Metrics
duration: 12min
completed: 2026-03-26
---

# Phase 3 Plan 01: agent_framework Foundation Summary

**Langfuse/prompt/config layer + CustomGemini LLM Gateway adapter + LlmCostHeadersPlugin + RouteExceptionHandler migrated into packages/agent_framework/ with all old import paths updated to core.***

## Performance

- **Duration:** ~12 min
- **Started:** 2026-03-26T09:56:50Z
- **Completed:** 2026-03-26T10:09:00Z
- **Tasks:** 2
- **Files modified:** 11

## Accomplishments
- Framework configs: LANGFUSE_*, SESSION_SERVICE_URL, FEATURE_FLAG_KEY all sourced from env/config center
- Langfuse client singleton with graceful degradation — returns None when credentials missing, never crashes at startup
- prompt_loader supports both Langfuse (non-local) and local file fallback (local env) via load_agent_prompt()
- CustomGemini model adapter enables routing LLM calls through LLM Gateway proxy URL
- LlmCostHeadersPlugin injects organization/session headers into every ADK LLM request
- RouteExceptionHandler catches all exception types and returns StandardResponse JSON

## Task Commits

Each task was committed atomically:

1. **Task 1: Create framework configs — config.py, langfuse.py, prompt_loader.py** - `5dbb716` (feat)
2. **Task 2: Create models/custom_gemini.py, plugins/llm_cost_headers_plugin.py, handlers/exception_handler.py** - `7f23f57` (feat)

## Files Created/Modified
- `packages/agent_framework/configs/config.py` — Framework infrastructure config (Langfuse, session service, feature flags)
- `packages/agent_framework/configs/langfuse.py` — Langfuse client singleton with graceful degradation
- `packages/agent_framework/configs/prompt_loader.py` — load_prompt() and load_agent_prompt() with env branching
- `packages/agent_framework/models/custom_gemini.py` — CustomGemini extends Gemini for LLM Gateway proxy
- `packages/agent_framework/plugins/llm_cost_headers_plugin.py` — LlmCostHeadersPlugin injects cost tracking headers
- `packages/agent_framework/handlers/exception_handler.py` — RouteExceptionHandler + 4 handler functions
- `packages/agent_framework/pyproject.toml` — Added newrelic >=10.0,<11.0 dependency

## Decisions Made
- `adk-session-client` is provided by `adk-lib-python` (internal Nexus package), no separate PyPI dependency needed
- `newrelic` added to agent_framework since services (Plan 02) use `@newrelic.agent.function_trace()`
- `LANGFUSE_BASE_URL` uses `.get("langfuse", {}).get("domain", "")` — safely returns empty string when local.yaml has no langfuse section

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
- `starlette.status.HTTP_422_UNPROCESSABLE_ENTITY` emits DeprecationWarning (should use `HTTP_422_UNPROCESSABLE_CONTENT`). This is a pre-existing pattern from the original codebase migrated as-is; out of scope for this plan.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All foundation modules importable and verified
- Plan 02 (session service, feedback service) can proceed with agent_framework imports
- Plan 03 (routers) can proceed with exception handler available

---
*Phase: 03-packages-agent-framework-adk*
*Completed: 2026-03-26*
