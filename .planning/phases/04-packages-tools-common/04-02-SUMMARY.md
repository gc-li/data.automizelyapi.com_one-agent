---
phase: 04-packages-tools-common
plan: 02
subsystem: tools_common
tags: [rag, knowledge-tools, factory-pattern, adk, exports]
dependency_graph:
  requires: [04-01, 02-packages-core, 03-packages-agent-framework-adk]
  provides: [search_knowledge_base factory, tools_common public API]
  affects: [apps/feed-copilot (future), any Sub Agent using RAG)
tech_stack:
  added: []
  patterns: [factory-pattern closure for ADK tool config injection, eager direct imports in __init__.py]
key_files:
  created:
    - packages/tools_common/knowledge_tools.py
  modified:
    - packages/tools_common/__init__.py
decisions:
  - search_knowledge_base is a factory (not a plain function) so each Sub Agent can inject its own Dify workflow credentials without module-level globals
  - _search inner closure holds the ADK-visible docstring (tool schema) while factory args carry config invisibly
  - create_jailbreak_detector included in __all__ alongside detect_jailbreak for consistency (recommended API for branded Sub Agents)
metrics:
  duration: 102s
  completed: 2026-03-26
  tasks_completed: 2
  files_created: 1
  files_modified: 1
---

# Phase 04 Plan 02: knowledge_tools and __init__.py exports Summary

RAG knowledge base search factory using closure pattern to inject per-Sub-Agent Dify workflow credentials, with full public API exports in tools_common __init__.py.

## What Was Built

### Task 1: knowledge_tools.py — search_knowledge_base factory

Created `packages/tools_common/knowledge_tools.py` with the `search_knowledge_base(workflow_url, workflow_key, am_api_key)` factory. The factory returns a `_search(query: str) -> str` closure that:

- Uses `HttpClient.sync_post` (from `core.clients.http_client`) directly
- Calls `get_user_id()` (from `core.utils.context`) at call time for request context
- Builds headers/payload from `core.constants.constant` keys and `core.configs.config.JSON_CONTENT_TYPE`
- Extracts document_name, score, url, title, content from Dify response structure
- Returns JSON-serialized results or `{"error": ...}` on failure
- Inner closure docstring is generic (no brand names) — suitable for any Sub Agent

### Task 2: __init__.py — public API exports

Updated `packages/tools_common/__init__.py` to match the `agent_framework/__init__.py` pattern:

- Module docstring with Public API listing
- Eager direct imports from all three tool modules
- `__all__` with 4 public names: `detect_jailbreak`, `create_jailbreak_detector`, `display_followup_questions`, `search_knowledge_base`

## Verification Results

All 5 phase-level success criteria satisfied:

| SC | Check | Result |
|----|-------|--------|
| SC-1 | `from tools_common.general_tools import detect_jailbreak` | PASS |
| SC-2 | `from tools_common.ui_tools import display_followup_questions` | PASS |
| SC-3 | `from tools_common.knowledge_tools import search_knowledge_base` | PASS |
| SC-4 | `detect_jailbreak` has ADK callback_context + llm_request sig | PASS |
| SC-5 | No `from apps.` imports in packages/tools_common/ | PASS |

Additional checks:
- No `from agent_framework.` imports in packages/tools_common/ — PASS
- Factory returns closure with `(query: str) -> str` signature — PASS
- No `DIFY_WORKFLOW_URL`, `AfterShip Feed`, or `TikTok Shop` references — PASS

## Commits

| Task | Commit | Description |
|------|--------|-------------|
| 1 | c29de83 | feat(04-02): create search_knowledge_base factory in knowledge_tools.py |
| 2 | c00ae79 | feat(04-02): update tools_common __init__.py with full public API exports |

## Deviations from Plan

None — plan executed exactly as written.

## Known Stubs

None — all functions are fully implemented with real logic.

## Self-Check: PASSED

- packages/tools_common/knowledge_tools.py: FOUND
- packages/tools_common/__init__.py: FOUND (modified)
- Commit c29de83: FOUND
- Commit c00ae79: FOUND
