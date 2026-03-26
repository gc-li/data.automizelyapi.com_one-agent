---
phase: 06-apps-feed-copilot
plan: 02
subsystem: api
tags: [python, feed-copilot, tools, product-listing, migration]

# Dependency graph
requires:
  - phase: 06-apps-feed-copilot-01
    provides: feed_copilot.configs.config (all business URLs), feed_copilot.tools.base_query (_build_headers, query functions), feed_copilot.tools.helpers (extract_essential_product_listing_info)
  - phase: 02-packages-core
    provides: core.clients.http_client, core.constants.constant, core.utils.context, core.utils.log
provides:
  - feed_copilot.tools.product_listing_tools with 10 query functions
  - feed_copilot.tools.product_listing_update_tools with 5 update functions
  - feed_copilot.tools.product_listing_task_tools with 4 task management functions
  - feed_copilot.tools.feed_events_tools with 1 feed events query function
  - feed_copilot.tools.plan_tools with 1 plan management utility
affects: [06-apps-feed-copilot-03, 06-apps-feed-copilot-04]

# Tech tracking
tech-stack:
  added: []
  patterns: [migrate-as-is-with-import-path-update, zero-external-deps-for-pure-utility]

key-files:
  created:
    - apps/feed_copilot/tools/product_listing_tools.py
    - apps/feed_copilot/tools/product_listing_update_tools.py
    - apps/feed_copilot/tools/product_listing_task_tools.py
    - apps/feed_copilot/tools/feed_events_tools.py
    - apps/feed_copilot/tools/plan_tools.py
  modified: []

key-decisions:
  - "MIGRATE_AS_IS for all 5 tool files: only import path prefixes updated, all business logic preserved verbatim"
  - "utils.log.LogUtil mapped to core.utils.log.LogUtil in product_listing_task_tools.py"
  - "plan_tools.py copied verbatim with zero import changes (pure json stdlib, no external deps)"
  - "conf/env/local.yaml in worktree updated with feed-copilot domain sections for verification (gitignored)"

# Metrics
duration: 6min
completed: 2026-03-26
---

# Phase 6 Plan 02: Tool Migration Summary

**MIGRATE_AS_IS migration of 5 product listing tool files — 20 functions importable with updated core.* and feed_copilot.* import paths**

## Performance

- **Duration:** 6 min
- **Started:** 2026-03-26T13:27:47Z
- **Completed:** 2026-03-26T13:33:47Z
- **Tasks:** 2
- **Files created:** 5

## Accomplishments

- Migrated `feed_copilot.tools.product_listing_tools` (10 functions): get_searchable_product_ids, get_product_listing_ids, get_product_listing_detail, get_product_listing_audit_versions, get_product_listing_performance, get_product_sync_settings, get_category_rules, get_category_attributes, get_sales_channel_category_ids_by_name, build_listing_operation_query
- Migrated `feed_copilot.tools.product_listing_update_tools` (5 functions): update_product_listing_settings, update_product_listing_attributes, update_product_listing_dimensions, update_product_listing_title_description, update_product_listing_link
- Migrated `feed_copilot.tools.product_listing_task_tools` (4 functions): create_map_task, create_publish_listing_task, create_batch_edit_attributes_task, get_task_status
- Migrated `feed_copilot.tools.feed_events_tools` (1 function): get_feed_events_by_resource_id
- Migrated `feed_copilot.tools.plan_tools` (1 function): update_plan — verbatim copy, zero external deps

## Task Commits

1. **Task 1: Migrate product_listing_tools.py and product_listing_update_tools.py** - `e2a670e` (feat)
2. **Task 2: Migrate product_listing_task_tools.py, feed_events_tools.py, and plan_tools.py** - `bc0253f` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created

- `apps/feed_copilot/tools/product_listing_tools.py` - 10 product listing query functions
- `apps/feed_copilot/tools/product_listing_update_tools.py` - 5 product listing update functions
- `apps/feed_copilot/tools/product_listing_task_tools.py` - 4 async task management functions
- `apps/feed_copilot/tools/feed_events_tools.py` - 1 feed events query function
- `apps/feed_copilot/tools/plan_tools.py` - 1 plan management utility (stdlib only)

## Import Path Mapping Applied

All files updated with these import prefix changes:
- `from clients.http_client import HttpClient` → `from core.clients.http_client import HttpClient`
- `from configs.config import X` → `from feed_copilot.configs.config import X`
- `from constants.constant import X` → `from core.constants.constant import X`
- `from utils.context import X` → `from core.utils.context import X`
- `from utils.log import LogUtil` → `from core.utils.log import LogUtil`
- `from tools.base_query import X` → `from feed_copilot.tools.base_query import X`
- `from tools.helpers import X` → `from feed_copilot.tools.helpers import X`
- `from tools.product_listing_tools import X` → `from feed_copilot.tools.product_listing_tools import X`

## Decisions Made

- `utils.log.LogUtil` from old codebase maps to `core.utils.log.LogUtil` in new monorepo (consistent with other core.utils.* mappings)
- `plan_tools.py` copied verbatim with zero import changes — the plan specification (`zero external deps, copy verbatim`) was confirmed correct: the file only imports `json` from stdlib
- `google.adk.tools.tool_context.ToolContext` import left unchanged in task tools (external package, not subject to path remapping)
- `conf/env/local.yaml` in worktree updated with business domain sections to unblock import verification (gitignored, not committed)

## Deviations from Plan

None — plan executed exactly as written. All 5 files migrated MIGRATE_AS_IS with only import path prefix changes applied.

## Known Stubs

None — all 5 tool files are complete functional implementations. No placeholder data or TODO items that affect tool behavior.

## Self-Check: PASSED

All created files verified present:
- apps/feed_copilot/tools/product_listing_tools.py — FOUND
- apps/feed_copilot/tools/product_listing_update_tools.py — FOUND
- apps/feed_copilot/tools/product_listing_task_tools.py — FOUND
- apps/feed_copilot/tools/feed_events_tools.py — FOUND
- apps/feed_copilot/tools/plan_tools.py — FOUND

Commits verified:
- e2a670e — FOUND
- bc0253f — FOUND

---
*Phase: 06-apps-feed-copilot*
*Completed: 2026-03-26*
