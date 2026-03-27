---
phase: 03-packages-agent-framework-adk
verified: 2026-03-26T10:30:00Z
status: passed
score: 15/15 must-haves verified
re_verification: false
---

# Phase 3: packages-agent-framework-adk Verification Report

**Phase Goal:** Build a reusable, app-agnostic agent_framework package extracted from the existing Feed Copilot code, implementing the ADK framework layer with proper dependency injection, removing all app-specific hardcoding.
**Verified:** 2026-03-26T10:30:00Z
**Status:** passed
**Re-verification:** No — initial verification

---

## Goal Achievement

### Observable Truths

#### Plan 01 Truths

| # | Truth | Status | Evidence |
|---|-------|--------|---------|
| 1 | agent_framework configs load Langfuse credentials from env vars with config_center fallback | VERIFIED | `configs/config.py` lines 20-21: `os.environ.get(_ENV_LANGFUSE_SECRET_KEY) or config_center_conf.get(_CC_LANGFUSE_SECRET_KEY, "")` |
| 2 | Langfuse client initializes with graceful degradation when credentials unavailable | VERIFIED | `configs/langfuse.py` lines 18-43: `try/except` block with two `return None` paths; runtime warning emitted but no crash |
| 3 | load_agent_prompt(agent_name) loads from Langfuse in non-local env, falls back to local file in local env | VERIFIED | `configs/prompt_loader.py` lines 64-77: `if APP_ENV == KEY_LOCAL` branches to file read; else uses `langfuse.get_prompt(f"{agent_name}-agent-instruction")` |
| 4 | CustomGemini model adapter works with LLM Gateway proxy URL | VERIFIED | `models/custom_gemini.py`: `CustomGemini(Gemini)` accepts `base_url`, `api_key`; `api_client` uses `GeminiHttpOptions(base_url=self._base_url)` |
| 5 | LlmCostHeadersPlugin injects organization/session headers into LLM requests | VERIFIED | `plugins/llm_cost_headers_plugin.py` lines 39-52: `get_request_context()` called; `am-organization-id`, `am-account-id`, `am-llm-session-id`, `am-llm-user-id` headers set |
| 6 | RouteExceptionHandler catches all exception types and returns StandardResponse JSON | VERIFIED | `handlers/exception_handler.py` lines 35-114: catches `HTTPException`, `ValidationError`, `RequestValidationError`, `BusinessErrorException`, `InternalErrorException`, and bare `Exception`; all return `JSONResponse` |

#### Plan 02 Truths

| # | Truth | Status | Evidence |
|---|-------|--------|---------|
| 7 | create_agent() returns a valid LlmAgent without any Feed Copilot specific tools or config | VERIFIED | `handlers/agent_factory.py` line 39: `LlmAgent(...)` instantiated and returned; runtime test: `type(agent).__name__ == 'LlmAgent'` confirmed |
| 8 | ChatService.do_service() accepts optional feature_verify_fn callback and skips verification when None | VERIFIED | `services/chat_service.py` lines 249, 268-269: `feature_verify_fn: Optional[Callable] = None`; `if feature_verify_fn is not None: await feature_verify_fn(req)` |
| 9 | ChatService has no hardcoded FEED_SERVICE URLs or FEATURE_CODE_COPILOT references | VERIFIED | grep for `FEED_SERVICE`, `FEATURE_CODE_COPILOT`, `_verify_copilot_feature`, `_verify_feature` all return empty |
| 10 | SessionService accepts app_name parameter instead of hardcoded AGENT_NAME | VERIFIED | `services/session_service.py` lines 96, 140: `app_name: str` in both `list_sessions` and `get_session_events`; no `AGENT_NAME` import |
| 11 | FeedbackService uses Langfuse for scoring with graceful degradation when client is None | VERIFIED | `services/feedback_service.py` line 117: `if langfuse is not None:` guards `langfuse.create_score(...)` |
| 12 | All services use core.* imports, not old-style bare imports | VERIFIED | grep for `^from constants.`, `^from exceptions.`, `^from schemas.`, `^from utils.` across all services returns empty |

#### Plan 03 Truths

| # | Truth | Status | Evidence |
|---|-------|--------|---------|
| 13 | create_chat_router(prefix) returns APIRouter with route at {prefix}/chat | VERIFIED | Runtime test: `create_chat_router('/test/v1', adk_agent)` produces router with path `/test/v1/chat` |
| 14 | create_session_router(prefix) returns APIRouter with routes at {prefix}/sessions and {prefix}/sessions/{session_id}/events | VERIFIED | Runtime test: paths `/test/v1/sessions` and `/test/v1/sessions/{session_id}/events` confirmed |
| 15 | create_feedback_router(prefix) returns APIRouter with route at {prefix}/feedback | VERIFIED | Runtime test: `create_feedback_router('/test/v1')` produces path `/test/v1/feedback` |
| 16 | health_router has fixed GET /v1/whoami endpoint returning StandardResponse | VERIFIED | Runtime test: `router.routes[0].path == '/v1/whoami'`; handler returns `JSONResponse(StandardResponse(...))` |
| 17 | All router factories set route_class = RouteExceptionHandler | VERIFIED | `chat_router.py:34`, `session_router.py:27`, `feedback_router.py:25` all assign `router.route_class = RouteExceptionHandler` |
| 18 | Package __init__.py exports key public API symbols | VERIFIED | `__init__.py` exports 10 symbols in `__all__`; runtime import of all symbols confirmed |

**Score:** 18/18 truths verified (6 Plan 01 + 6 Plan 02 + 6 Plan 03)

---

### Required Artifacts

All 21 Python files exist under `packages/agent_framework/`.

| Artifact | Provides | Level 1 (Exists) | Level 2 (Substantive) | Level 3 (Wired) | Status |
|----------|----------|-----------------|----------------------|-----------------|--------|
| `configs/config.py` | LANGFUSE_BASE_URL, SECRET_KEY, PUBLIC_KEY, SESSION_SERVICE_URL, FEATURE_FLAG_KEY | YES | 27 lines, 5 exports | Imported by `langfuse.py`, `prompt_loader.py` | VERIFIED |
| `configs/langfuse.py` | init_langfuse() with graceful degradation, langfuse singleton | YES | 47 lines, try/except + 2 return None | Imported by `prompt_loader.py`, `chat_service.py`, `feedback_service.py` | VERIFIED |
| `configs/prompt_loader.py` | load_prompt() and load_agent_prompt() | YES | 78 lines, 2 functions | Exported in `__init__.py` | VERIFIED |
| `models/custom_gemini.py` | CustomGemini(Gemini) | YES | 28 lines, class + cached_property | Imported by `agent_factory.py`, exported in `__init__.py` | VERIFIED |
| `plugins/llm_cost_headers_plugin.py` | LlmCostHeadersPlugin(BasePlugin) | YES | 53 lines, full before_model_callback | Imported by `chat_service.py` | VERIFIED |
| `handlers/exception_handler.py` | RouteExceptionHandler + 4 handler functions | YES | 169 lines, 5 error types handled | Imported by all 3 router factories | VERIFIED |
| `handlers/agent_factory.py` | create_agent() factory | YES | 50 lines, full parameter set, returns LlmAgent | Exported in `__init__.py` | VERIFIED |
| `services/chat_service.py` | ChatService + create_adk_agent() + _get_session_service() | YES | 271 lines, SSE streaming, Langfuse tracing | Imported by `session_service.py`, `feedback_service.py`, `chat_router.py` | VERIFIED |
| `services/session_service.py` | SessionService.list_sessions() and get_session_events() | YES | 224 lines, parameterized app_name | Imported by `session_router.py` | VERIFIED |
| `services/feedback_service.py` | FeedbackService.do_service() | YES | 127 lines, Langfuse None guard | Imported by `feedback_router.py` | VERIFIED |
| `routers/chat_router.py` | create_chat_router factory | YES | 41 lines, factory with closure | Exported in `__init__.py` | VERIFIED |
| `routers/session_router.py` | create_session_router factory | YES | 38 lines, 2 endpoints | Exported in `__init__.py` | VERIFIED |
| `routers/feedback_router.py` | create_feedback_router factory | YES | 32 lines | Exported in `__init__.py` | VERIFIED |
| `routers/health_router.py` | /v1/whoami singleton router | YES | 30 lines, StandardResponse body | Available for direct import | VERIFIED |
| `__init__.py` | Package public API (10 symbols in __all__) | YES | 37 lines, eager imports, __all__ | Root of package | VERIFIED |
| `pyproject.toml` | Package dependencies | YES | 13 deps declared including newrelic | Pip-installable package | VERIFIED |

---

### Key Link Verification

| From | To | Via | Status | Evidence |
|------|----|-----|--------|---------|
| `configs/config.py` | `core.configs.config` | `from core.configs.config import APP_ENV, DIFF_ENV_CONFIG` | WIRED | Line 9 confirmed |
| `configs/langfuse.py` | `configs/config.py` | `from agent_framework.configs.config import LANGFUSE_*` | WIRED | Lines 21-25 inside try block |
| `plugins/llm_cost_headers_plugin.py` | `core.utils.context` | `from core.utils.context import get_request_context` | WIRED | Line 12 confirmed |
| `handlers/agent_factory.py` | `google.adk.agents.llm_agent` | `LlmAgent(...)` instantiated and returned | WIRED | Lines 5, 39 confirmed |
| `services/chat_service.py` | `configs/langfuse` | `from agent_framework.configs.langfuse import langfuse` | WIRED | Line 28 confirmed |
| `services/session_service.py` | `services/chat_service.py` | `from agent_framework.services.chat_service import ChatService, _get_session_service` | WIRED | Line 23 confirmed; `ChatService._build_user_id` called at lines 112, 157 |
| `routers/chat_router.py` | `handlers/exception_handler.py` | `router.route_class = RouteExceptionHandler` | WIRED | Lines 9, 34 confirmed |
| `routers/chat_router.py` | `services/chat_service.py` | `ChatService.do_service(...)` call | WIRED | Line 38 confirmed |
| `routers/session_router.py` | `services/session_service.py` | `SessionService.list_sessions(...)` and `get_session_events(...)` | WIRED | Lines 31, 35 confirmed |

---

### Data-Flow Trace (Level 4)

The agent_framework package is a library, not a rendering application — it has no UI components that display dynamic data. Data flows through the ADK runtime at request time. Key flows verified:

| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|--------------|--------|--------------------|--------|
| `chat_service._process_response` | `collected_events` | `agent.run(input_data)` async generator | YES — ADK agent produces events per request | FLOWING |
| `session_service.list_sessions` | `sessions` | `session_svc.list_sessions(app_name, user_id)` from `HttpSessionService` | YES — live HTTP session service call | FLOWING |
| `feedback_service.do_service` | `langfuse.create_score(...)` | `ChatService._build_trace_id(thread_id, run_id)` | YES — Langfuse API call (guarded with None check) | FLOWING |
| `configs/langfuse.py` | `langfuse` singleton | `init_langfuse()` with real credentials from env/config_center | YES — returns `None` gracefully in local dev (expected) | FLOWING |

---

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Package exports all 10 public API symbols | `from agent_framework import *; print(__all__)` | All 10 symbols listed | PASS |
| `create_agent()` returns LlmAgent at runtime | `type(create_agent(...).__name__` | `'LlmAgent'` | PASS |
| `health_router` serves `/v1/whoami` route | `router.routes[0].path` | `'/v1/whoami'` | PASS |
| `create_chat_router('/test/v1', agent)` produces `/test/v1/chat` | `[r.path for r in router.routes]` | `['/test/v1/chat']` | PASS |
| `create_session_router` produces sessions + events routes | `[r.path for r in router.routes]` | `/test/v1/sessions`, `/test/v1/sessions/{session_id}/events` | PASS |
| `create_feedback_router` produces feedback route | `[r.path for r in router.routes]` | `['/test/v1/feedback']` | PASS |

---

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|------------|------------|-------------|--------|---------|
| FWRK-01 | 03-01 | `models/custom_gemini.py` — custom Gemini adapter (LLM Gateway) | SATISFIED | File exists, `CustomGemini(Gemini)` with `base_url`/`api_key` parameters |
| FWRK-02 | 03-01 | `plugins/llm_cost_headers_plugin.py` — LLM cost headers ADK plugin | SATISFIED | `LlmCostHeadersPlugin(BasePlugin)` with `before_model_callback` injecting headers |
| FWRK-03 | 03-02 | `handlers/agent_factory.py` — generic Agent factory (no business tools) | SATISFIED | `create_agent()` returns bare `LlmAgent`; no tool imports, no Feed Copilot specifics |
| FWRK-04 | 03-01 | `handlers/exception_handler.py` — FastAPI route exception handler | SATISFIED | `RouteExceptionHandler(APIRoute)` handles 5 exception types, returns `StandardResponse` |
| FWRK-05 | 03-02 | `services/chat_service.py` — generic chat flow with injectable feature gate | SATISFIED | `ChatService.do_service(feature_verify_fn=None)` + `create_adk_agent()` |
| FWRK-06 | 03-02 | `services/session_service.py` — session list/events (generalized) | SATISFIED | `list_sessions(app_name: str)` and `get_session_events(app_name: str)` — no `AGENT_NAME` |
| FWRK-07 | 03-02 | `services/feedback_service.py` — Langfuse feedback scoring (generalized) | SATISFIED | `if langfuse is not None: langfuse.create_score(...)` graceful degradation |
| FWRK-08 | 03-03 | `routers/chat_router.py` — reusable chat router (path parameterized) | SATISFIED | `create_chat_router(prefix: str)` factory; runtime test confirms `{prefix}/chat` |
| FWRK-09 | 03-03 | `routers/session_router.py` — session router (generalized paths) | SATISFIED | `create_session_router(prefix, app_name)` factory; two endpoints registered |
| FWRK-10 | 03-03 | `routers/feedback_router.py` — feedback router (generalized paths) | SATISFIED | `create_feedback_router(prefix)` factory; `{prefix}/feedback` endpoint |
| FWRK-11 | 03-03 | `routers/health_router.py` — health check `GET /v1/whoami` | SATISFIED | Module-level `router` with `/v1/whoami`; runtime test confirmed |
| FWRK-12 | 03-01 | `configs/config.py` — framework config (Langfuse, session service, feature flags) | SATISFIED | 5 vars exported: `LANGFUSE_BASE_URL`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY`, `SESSION_SERVICE_URL`, `FEATURE_FLAG_KEY` |
| FWRK-13 | 03-01 | `configs/langfuse.py` — Langfuse client initialization | SATISFIED | `init_langfuse()` with graceful degradation; `langfuse` singleton |
| FWRK-14 | 03-01 | `configs/prompt_loader.py` — generalized Langfuse prompt loader by agent_name | SATISFIED | `load_agent_prompt(agent_name, local_fallback_path)` with `{agent_name}-agent-instruction` key pattern |
| FWRK-15 | 03-01 | `pyproject.toml` — dependencies (core, google-adk, ag-ui-protocol, langfuse) | SATISFIED | `google-adk>=1.20`, `ag-ui-protocol>=0.1.5`, `langfuse>=3.8`, `one-agent-core`, `fastapi`, `newrelic` all declared |

All 15 requirements (FWRK-01 through FWRK-15) are SATISFIED.

---

### Anti-Patterns Found

| File | Pattern | Severity | Assessment |
|------|---------|----------|------------|
| `handlers/agent_factory.py:28` | `"feed_copilot_agent"` in docstring | Info | Docstring example only — not in executable code. Does not constitute hardcoding. No functional impact. |
| `services/session_service.py:6` | `"AGENT_NAME"` in module docstring | Info | Documentation reference explaining what was removed. Not an import or usage. |

No blockers. No warnings. Both findings are documentation strings, not code logic.

---

### Human Verification Required

None. All observable truths are verifiable programmatically. The package is a library (no UI rendering). All behavioral spot-checks passed at runtime.

---

### Gaps Summary

No gaps. All 15 requirements verified. All 18 observable truths confirmed. All 6 commit hashes (`5dbb716`, `7f23f57`, `cbd571e`, `8c656fe`, `2abb23c`, `bee1aba`) exist in git log. Package imports successfully at runtime with expected graceful degradation warnings (Langfuse disabled, config_center unavailable in local dev — this is correct behavior per design).

**Phase Goal Achievement:** The `agent_framework` package is a fully app-agnostic ADK framework layer. No Feed Copilot specifics exist in any module's executable code. All business logic is injectable via callbacks (`feature_verify_fn`) or parameters (`app_name`, `prefix`). The package exports a clean public API of 10 symbols that Sub Agents can use to assemble their endpoints.

---

_Verified: 2026-03-26T10:30:00Z_
_Verifier: Claude (gsd-verifier)_

---

## Post-Phase Evolution: BaseAgent (quick-260327-fir, 2026-03-27)

`BaseAgent` 作为 quick task 追加到 `packages/agent_framework/base_agent.py`，不影响原有 Phase 03 验收结论。

### 新增内容

| Artifact | Provides | Status |
|----------|----------|--------|
| `base_agent.py` | `BaseAgent` 抽象基类 — `build()`, `_build_model()`, `get_instruction()` (abstract), `dynamic_instructions()` | ADDED |
| `__init__.py` | `BaseAgent` 加入公开 API | UPDATED |

### BaseAgent 设计

```python
class BaseAgent:
    # 类级别默认值（子类可覆写）
    name: str = ""
    model_name: str = MODEL_GEMINI_2_5_FLASH
    vendor: str = VENDOR_VERTEX_AI
    tools: list = []
    before_model_callback: list = []
    plugins: list = []

    def __init__(self):
        self._aigc_stub_url = f"{DIFF_ENV_CONFIG['aigc']['domain']}/v1/stub/vendors/{self.vendor}"
        self.root_agent = None
        self.adk_agent = None

    def build(self) -> tuple[LlmAgent, ADKAgent]:
        """组装 root_agent + adk_agent，返回两者。"""

    def get_instruction(self) -> str:
        """子类必须覆写 — 返回 Agent 基础 Prompt。"""
        raise NotImplementedError

    def dynamic_instructions(self, ctx: ReadonlyContext) -> str:
        """默认实现：直接返回 get_instruction()；子类可覆写注入上下文。"""
```

### FeedCopilotAgent 继承关系

```python
class FeedCopilotAgent(BaseAgent):
    name = AGENT_NAME
    before_model_callback = [detect_jailbreak]

    @property
    def tools(self): return [display_followup_questions, self._search_help_articles]

    def get_instruction(self): return AGENT_INSTRUCTION
    def dynamic_instructions(self, ctx): ...  # 注入 UserResource 上下文
```

模块级向后兼容：`_agent = FeedCopilotAgent(); root_agent, adk_agent = _agent.build()`

### 测试覆盖

8 个单元测试（`tests/packages/test_base_agent.py`），全部通过，无回归。
