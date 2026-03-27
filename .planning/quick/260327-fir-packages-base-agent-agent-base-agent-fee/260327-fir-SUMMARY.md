---
phase: quick-260327-fir
plan: 01
subsystem: packages/agent_framework, apps/feed_copilot
tags: [base-agent, refactor, inheritance, tdd]
dependency_graph:
  requires: [agent_framework.handlers.agent_factory, agent_framework.services.chat_service, agent_framework.models.custom_gemini, core.configs.config, core.constants.constant]
  provides: [agent_framework.base_agent.BaseAgent]
  affects: [apps/feed_copilot/agent.py]
tech_stack:
  added: []
  patterns: [Template Method (get_instruction/dynamic_instructions), Class-level defaults with instance override]
key_files:
  created:
    - packages/agent_framework/base_agent.py
    - tests/packages/test_base_agent.py
  modified:
    - packages/agent_framework/__init__.py
    - apps/feed_copilot/agent.py
decisions:
  - "BaseAgent uses class-level attribute defaults (model_name, vendor, tools, before_model_callback, plugins) — subclasses override at class level for static config or instance level for dynamic config (e.g., tools property)"
  - "FeedCopilotAgent.tools implemented as @property to access self._search_help_articles (instance-created in __init__)"
  - "dynamic_instructions kept in FeedCopilotAgent override (not get_instruction) — BaseAgent default returns get_instruction() unchanged; subclasses enrich with context"
  - "before_model_callback = [detect_jailbreak] as class attribute on FeedCopilotAgent — no per-instance state needed"
metrics:
  duration: "5 minutes"
  completed_date: "2026-03-27"
  tasks_completed: 2
  files_changed: 4
---

# Quick Task 260327-fir: BaseAgent class in agent_framework + feed_copilot refactor

**One-liner:** BaseAgent class encapsulates AIGC URL building, CustomGemini creation, and ADK agent assembly boilerplate; FeedCopilotAgent subclasses it with zero duplicated setup code.

## What Was Built

### Task 1: BaseAgent class (TDD)

Created `packages/agent_framework/base_agent.py`:

- Class-level defaults: `model_name = MODEL_GEMINI_2_5_FLASH`, `vendor = VENDOR_VERTEX_AI`, `tools = []`, `before_model_callback = []`, `plugins = []`
- `__init__`: builds `_aigc_stub_url = "{domain}/v1/stub/vendors/{vendor}"` from `DIFF_ENV_CONFIG`
- `_build_model()`: creates `CustomGemini(model, base_url, api_key)`
- `build()`: calls `create_agent()` then `create_adk_agent()`, returns `(root_agent, adk_agent)`
- `get_instruction()`: raises `NotImplementedError` — forces subclass override
- `dynamic_instructions(ctx)`: default returns `get_instruction()`; subclasses override for context injection
- Exported from `agent_framework/__init__.py`

8 unit tests written following TDD RED → GREEN cycle in `tests/packages/test_base_agent.py`.

### Task 2: FeedCopilotAgent refactor

Rewrote `apps/feed_copilot/agent.py` to use `class FeedCopilotAgent(BaseAgent)`:

- `name = AGENT_NAME` class attribute
- `before_model_callback = [detect_jailbreak]` class attribute
- `tools` as `@property` returning `[display_followup_questions, self._search_help_articles]`
- `__init__`: creates `_search_help_articles` via `search_knowledge_base(...)`, then calls `super().__init__()`
- `get_instruction()`: returns `AGENT_INSTRUCTION`
- `dynamic_instructions(ctx)`: overrides with user resource context injection (same logic as before)
- Module-level `_agent = FeedCopilotAgent(); root_agent, adk_agent = _agent.build()` preserves backward compat

Removed imports: `create_agent`, `CustomGemini`, `create_adk_agent`, `DIFF_ENV_CONFIG`, `MODEL_GEMINI_2_5_FLASH`, `VENDOR_VERTEX_AI`.

## Test Results

All 24 tests pass, no regressions:
- 8 new: `tests/packages/test_base_agent.py`
- 2 existing: `tests/apps/test_feed_copilot.py`
- 2 existing: `tests/apps/test_gateway.py`
- 3 existing: `tests/packages/test_agent_framework.py`
- 5 existing: `tests/packages/test_core.py`
- 4 existing: `tests/packages/test_tools_common.py`

## Commits

| Hash | Type | Description |
|------|------|-------------|
| c3f37e4 | test | add failing tests for BaseAgent class (TDD RED) |
| 1c44cf5 | feat | implement BaseAgent class in agent_framework (TDD GREEN) |
| a1f48e2 | feat | refactor feed_copilot to subclass BaseAgent |

## Deviations from Plan

None — plan executed exactly as written.

The only minor adaptation: tests were run with `PYTHONPATH` pointing to the worktree's `packages/` and `apps/` directories (and `conf/env/local.yaml` copied from main repo) since the `.venv`'s `.pth` file points to the main repo's packages. This is a worktree-level infrastructure detail, not a code deviation.

## Known Stubs

None. All data flows are wired: `FeedCopilotAgent.build()` returns real `LlmAgent` and `ADKAgent` instances at module load; backward-compat `root_agent` and `adk_agent` module-level exports are live objects.

## Self-Check: PASSED
