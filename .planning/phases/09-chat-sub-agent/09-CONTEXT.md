# Phase 9: Chat Sub Agent 单元测试 - Context

**Gathered:** 2026-03-27
**Status:** Ready for planning

<domain>
## Phase Boundary

Write `tests/apps/test_chat.py` — unit tests that verify ChatAgent assembly logic (inheritance, attributes, instruction) and gateway route registration for all `/chat/admin/v1/` paths. This phase closes CHAT-06 and completes the v1.1 test coverage for the Chat Sub Agent.

**Not in scope:** ChatAgent business logic tests, service layer tests (chat_service, session_service), integration tests requiring a live ADK agent or Langfuse.

</domain>

<decisions>
## Implementation Decisions

### Test File Organization
- **D-01:** All tests live in `tests/apps/test_chat.py` — both ChatAgent attribute assertions AND gateway route registration. ROADMAP specifies this file; no split with `test_gateway.py`.

### Coverage Depth
- **D-02:** Thorough attribute validation — assert all of: `issubclass(ChatAgent, BaseAgent)`, `ChatAgent.name == AGENT_NAME`, `ChatAgent.tools == [display_followup_questions]`, `detect_jailbreak in ChatAgent.before_model_callback`, `get_instruction()` returns the expected string literal.
- **D-03:** Route registration — Gateway TestClient asserts `/chat/admin/v1/chat`, `/chat/admin/v1/sessions`, `/chat/admin/v1/feedback` are registered (non-404 pattern from ROADMAP success criteria).

### Mocking Approach
- **D-04:** `sys.modules` pre-population to block ADK/Langfuse init before importing `chat.agent` — mirrors Phase 7's `test_gateway.py` pattern exactly. Inject `MagicMock()` for `chat.agent` when testing gateway route registration.
- **D-05:** For ChatAgent attribute tests, mock `tools_common.general_tools`, `tools_common.ui_tools`, and `agent_framework.base_agent` via `sys.modules` to allow importing `ChatAgent` without ADK initialization.
- **D-06:** Use `scope="module"` fixture for gateway app (same as `test_gateway.py`) to avoid re-importing per test.

### Coverage Threshold
- **D-07:** No new `fail_under` change — Phase 9 adds tests; overall coverage will rise above the current 49 threshold automatically. Do not change `fail_under` in `pyproject.toml`.

### Claude's Discretion
- Exact fixture naming and test function naming follows `test_gateway.py` conventions (snake_case, descriptive).
- Whether to use `@pytest.mark.asyncio` for route tests or sync TestClient — Claude decides based on what's simpler given existing patterns.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Existing test patterns
- `tests/apps/test_gateway.py` — Canonical mock pattern: sys.modules pre-population, module-scope fixture, httpx AsyncClient + ASGITransport. Replicate this pattern for test_chat.py.
- `tests/conftest.py` — Shared fixtures (mock_request_context, mock_headers). Do not duplicate.

### Phase 9 target files
- `apps/chat/agent.py` — ChatAgent class, attribute definitions, build() output
- `apps/chat/router.py` — Router aggregation, prefix used, imported adk_agent
- `apps/gateway/main.py` — Where chat_router is registered

### Requirements
- `.planning/REQUIREMENTS.md` §CHAT-06 — single requirement: unit tests covering ChatAgent assembly and route registration

### ROADMAP success criteria (authoritative)
From Phase 9 in ROADMAP.md:
1. `tests/apps/test_chat.py` exists, `poetry run pytest tests/apps/test_chat.py` all pass
2. `issubclass(ChatAgent, BaseAgent)` is True
3. Gateway TestClient for `/chat/admin/v1/` returns non-404

</canonical_refs>
