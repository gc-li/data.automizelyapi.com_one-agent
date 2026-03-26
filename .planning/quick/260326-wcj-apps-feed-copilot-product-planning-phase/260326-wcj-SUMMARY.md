---
phase: quick-260326-wcj
plan: 01
subsystem: apps/feed_copilot
tags: [cleanup, feed-copilot, chat-only, product-removal]
dependency_graph:
  requires: [06-apps-feed-copilot]
  provides: [chat-only feed_copilot Sub Agent]
  affects: [tests/apps/test_gateway.py, .planning/phases/06-apps-feed-copilot/06-CONTEXT.md]
tech_stack:
  added: []
  patterns: [chat-only Sub Agent with 2 shared tools from tools_common]
key_files:
  created: []
  modified:
    - apps/feed_copilot/agent.py
    - apps/feed_copilot/router.py
    - apps/feed_copilot/configs/config.py
    - tests/apps/test_gateway.py
    - .planning/phases/06-apps-feed-copilot/06-CONTEXT.md
decisions:
  - "Delete tools/, services/, routers/ directories — product business logic removed; will be re-planned separately"
  - "agent.py uses only 2 tools: display_followup_questions + search_help_articles from tools_common"
  - "config.py retains AGENT_NAME + Dify RAG config (4 constants) only"
metrics:
  duration: "~5 minutes"
  completed: "2026-03-26"
  tasks: 3
  files_modified: 5
  files_deleted: 15
---

# Quick Task 260326-wcj: Strip feed_copilot to Chat-Only Sub Agent

**One-liner:** Deleted all product business logic (15 files across tools/, services/, routers/) from feed_copilot, leaving a clean chat-only Sub Agent with 2 shared tools and 3 routes.

## Tasks Completed

| Task | Name | Commit | Key Changes |
|------|------|--------|-------------|
| 1 | Delete product business logic, simplify to chat-only | cab1656 | Delete 15 files; rewrite agent.py, router.py, config.py |
| 2 | Update tests to match chat-only feed_copilot | 2c8c3ed | Remove defunct recommend_router mocks from test_gateway.py |
| 3 | Update Phase 06 planning docs | 09c4d7a | Mark D-08~D-11 product decisions as REMOVED in 06-CONTEXT.md |

## What Was Done

### Deleted (15 files)

- `apps/feed_copilot/tools/` — entire directory (10 product tool files + __init__.py)
- `apps/feed_copilot/services/` — entire directory (recommend_service.py + __init__.py)
- `apps/feed_copilot/routers/` — entire directory (recommend_router.py + __init__.py)

### Modified

**apps/feed_copilot/agent.py**
- Removed all `from feed_copilot.tools import (...)` (28 product tool imports)
- Now imports only `display_followup_questions`, `search_help_articles` (instantiated inline from tools_common)
- `tools=` list reduced from 30+ entries to 2

**apps/feed_copilot/router.py**
- Removed `from feed_copilot.routers.recommend_router import router as recommend_router`
- Removed `router.include_router(recommend_router)` line
- Now has exactly 3 sub-routers: chat, session, feedback

**apps/feed_copilot/configs/config.py**
- Removed `MAX_CONCURRENT_WORKERS = 5`
- Removed all 7 `PRODUCT_LISTINGS_*` URL constants
- Removed all 4 `PRODUCTS_CENTER_*` URL constants
- Removed all 4 `FEED_SERVICE_*` URL constants
- Retains: `AGENT_NAME`, `DIFY_BASE_URL`, `DIFY_WORKFLOW_URL`, `DIFY_RAG_WORKFLOW_KEY`

**tests/apps/test_gateway.py**
- Removed sys.modules mock for `feed_copilot.routers.recommend_router`
- Removed sys.modules mock for `feed_copilot.routers`
- Kept `feed_copilot.agent` mock (still needed to prevent ADK/Langfuse init)

## Verification

- `apps/feed_copilot/tools/`, `services/`, `routers/` directories: ABSENT
- `grep -r "product_listing|products_center|feed_service|recommend" apps/feed_copilot/ --include="*.py"`: no matches
- `python -m pytest tests/ -x -q`: **16 passed, 0 failures**
- Gateway still registers `/feed-copilot/admin/v1/chat`, `/sessions`, `/feedback`

## Deviations from Plan

None — plan executed exactly as written.

## Known Stubs

None — no stubs; product logic was intentionally deleted (not stubbed).

## Self-Check: PASSED

- [x] `apps/feed_copilot/tools/` — ABSENT (deleted)
- [x] `apps/feed_copilot/services/` — ABSENT (deleted)
- [x] `apps/feed_copilot/routers/` — ABSENT (deleted)
- [x] `apps/feed_copilot/agent.py` — EXISTS, 2 tools only
- [x] `apps/feed_copilot/router.py` — EXISTS, 3 routes only
- [x] `apps/feed_copilot/configs/config.py` — EXISTS, 4 constants only
- [x] All 3 commits verified: cab1656, 2c8c3ed, 09c4d7a
- [x] 16 tests pass
