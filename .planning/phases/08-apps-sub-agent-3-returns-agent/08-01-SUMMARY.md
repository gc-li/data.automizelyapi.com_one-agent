---
phase: "08"
plan: "01"
name: "apps-returns-agent-foundation"
subsystem: "apps/sub-agent-3"
tags: ["sub-agent", "returns", "BaseAgent", "router", "gateway"]
dependency_graph:
  requires: ["agent_framework.base_agent.BaseAgent", "tools_common", "core"]
  provides: ["returns_agent package", "returns_agent router at /returns-agent/admin/v1"]
  affects: ["apps/gateway/main.py", "root pyproject.toml workspace"]
tech_stack:
  added: ["returns_agent package (apps/sub-agent-3)"]
  patterns: ["BaseAgent inheritance", "Router aggregation", "Poetry workspace member"]
key_files:
  created:
    - apps/sub-agent-3/pyproject.toml
    - apps/sub-agent-3/returns_agent/__init__.py
    - apps/sub-agent-3/returns_agent/configs/__init__.py
    - apps/sub-agent-3/returns_agent/configs/config.py
    - apps/sub-agent-3/returns_agent/configs/prompt.py
    - apps/sub-agent-3/returns_agent/prompts/agent_instruction.md
    - apps/sub-agent-3/returns_agent/agent.py
    - apps/sub-agent-3/returns_agent/router.py
  modified:
    - apps/gateway/main.py
    - pyproject.toml
decisions:
  - "ReturnsAgent mirrors FeedCopilotAgent structure exactly — same BaseAgent inheritance pattern, same tool list (jailbreak + search_knowledge_base + display_followup_questions)"
  - "DIFY_RAG_WORKFLOW_KEY reuses same env/CC constants as feed_copilot for now — returns agent will need its own key when production Dify workflow is created"
  - "returns_agent included in root pyproject.toml packages[] with from='apps/sub-agent-3' — consistent with feed_copilot from='apps' pattern"
metrics:
  duration_seconds: 141
  completed_date: "2026-03-27"
  tasks_completed: 4
  files_created: 8
  files_modified: 2
---

# Phase 08 Plan 01: Returns Agent Foundation Summary

## One-liner

Returns Sub Agent in apps/sub-agent-3 subclassing BaseAgent with chat/session/feedback routes at /returns-agent/admin/v1, registered in Gateway.

## What Was Built

Created the Returns Sub Agent (`apps/sub-agent-3/returns_agent`) following the exact same structure as `apps/feed_copilot`:

- **Package structure**: `pyproject.toml` declaring `one-agent-returns-agent`, with `agent_framework` and `tools_common` deps
- **configs/config.py**: `AGENT_NAME = "returns_agent"`, Dify RAG config
- **configs/prompt.py**: `load_agent_prompt("returns_agent", ...)` with local file fallback
- **prompts/agent_instruction.md**: Placeholder instruction for local dev
- **agent.py**: `ReturnsAgent(BaseAgent)` with jailbreak detection, `search_knowledge_base` + `display_followup_questions` tools, `dynamic_instructions()` for user resource context injection
- **router.py**: Aggregates chat/session/feedback routers under `/returns-agent/admin/v1`
- **Gateway**: `main.py` imports and registers `returns_agent_router`
- **Workspace**: Root `pyproject.toml` adds `returns_agent` to `packages[]`, ruff `src` and `known-first-party`

## Tasks Completed

| Task | Description | Commit |
|------|-------------|--------|
| 1 | Create returns_agent package structure | 61902a4 |
| 2 | Implement ReturnsAgent class (agent.py) | e561931 |
| 3 | Create router.py | 5d5559d |
| 4 | Register in Gateway and workspace | 3c8eb5a |

## Verification Results

- `apps/sub-agent-3/returns_agent/` has all 8 required files
- `apps/gateway/main.py` registers `returns_agent_router`
- Root `pyproject.toml` `packages[]` includes `returns_agent` entry
- Architecture check: no cross-app imports in `apps/sub-agent-3/` (single-direction dependency rule satisfied)

## Deviations from Plan

None - plan executed exactly as written.

## Known Stubs

1. `apps/sub-agent-3/returns_agent/prompts/agent_instruction.md` — placeholder instruction text. Production instruction will be managed via Langfuse.
2. `DIFY_RAG_WORKFLOW_KEY` in `configs/config.py` reuses same env constant as feed_copilot (`ENV_DIFY_RAG_WORKFLOW_KEY`). A separate env var / CC key for returns agent's own Dify workflow should be created when the production workflow is set up.

These stubs are intentional and do not prevent the plan goal (structural foundation) from being achieved. The Langfuse prompt and dedicated Dify key are future operational concerns.

## Self-Check: PASSED

Files created:
- FOUND: apps/sub-agent-3/pyproject.toml
- FOUND: apps/sub-agent-3/returns_agent/__init__.py
- FOUND: apps/sub-agent-3/returns_agent/agent.py
- FOUND: apps/sub-agent-3/returns_agent/router.py
- FOUND: apps/gateway/main.py (modified)

Commits:
- FOUND: 61902a4
- FOUND: e561931
- FOUND: 5d5559d
- FOUND: 3c8eb5a
