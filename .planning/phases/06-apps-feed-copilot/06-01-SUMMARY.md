---
phase: 06-apps-feed-copilot
plan: 01
subsystem: api
tags: [python, feed-copilot, config, prompt, http-client, business-urls]

# Dependency graph
requires:
  - phase: 02-packages-core
    provides: core.configs.config (DIFF_ENV_CONFIG), core.constants.constant, core.clients.http_client, core.utils.context
  - phase: 03-packages-agent-framework-adk
    provides: agent_framework.configs.prompt_loader (load_agent_prompt)
provides:
  - feed_copilot.configs.config with all business URL constants (product_listings, products_center, feed_service, dify)
  - feed_copilot.configs.prompt with load_agent_prompt wrapper
  - feed_copilot.prompts.agent_instruction.md local fallback placeholder
  - feed_copilot.tools.base_query with _build_headers, get_product_listing_by_id, get_products_center_product_by_id, update_product_listing_by_id
  - feed_copilot.tools.helpers with extract_essential_product_listing_info, extract_essential_products_center_product_info
affects: [06-apps-feed-copilot-02, 06-apps-feed-copilot-03]

# Tech tracking
tech-stack:
  added: []
  patterns: [business-url-config-in-apps, core-infra-in-packages, prompt-loader-pattern]

key-files:
  created:
    - apps/feed_copilot/configs/__init__.py
    - apps/feed_copilot/configs/config.py
    - apps/feed_copilot/configs/prompt.py
    - apps/feed_copilot/prompts/agent_instruction.md
    - apps/feed_copilot/tools/__init__.py
    - apps/feed_copilot/tools/base_query.py
    - apps/feed_copilot/tools/helpers.py
  modified:
    - packages/core/constants/constant.py
    - conf/env/local.yaml.example

key-decisions:
  - "Business URL constants (product_listings, products_center, feed_service, dify) placed in feed_copilot.configs.config, not in packages/core (per D-11, D-12)"
  - "ENV_DIFY_RAG_WORKFLOW_KEY and CC_DIFY_RAG_WORKFLOW_KEY added to core.constants.constant (deferred from Phase 2 per D-20)"
  - "conf/env/local.yaml.example updated with feed-copilot service domain sections for future developers"
  - "tools/__init__.py is empty placeholder; aggregated exports added in Plan 03 after all tool files exist"

patterns-established:
  - "Sub-agent config pattern: import DIFF_ENV_CONFIG from core, define own business URLs"
  - "Prompt loading pattern: load_agent_prompt with local_fallback_path for local env"
  - "Tool base layer pattern: _build_headers + typed query functions importing from core.* and feed_copilot.configs.*"

requirements-completed: [FC-11, FC-13, FC-14, FC-15, FC-16]

# Metrics
duration: 4min
completed: 2026-03-26
---

# Phase 6 Plan 01: Feed Copilot Foundation Summary

**Business URL config, prompt loader, and HTTP tool base layer for Feed Copilot sub-agent — all 7 foundation modules importable**

## Performance

- **Duration:** 4 min
- **Started:** 2026-03-26T13:18:53Z
- **Completed:** 2026-03-26T13:22:53Z
- **Tasks:** 2
- **Files modified:** 9

## Accomplishments

- Created `feed_copilot.configs.config` with all business URLs for product_listings (11 URLs), products_center (4), feed_service (4), and dify (3) — strictly business-only, no LANGFUSE/GCS/LLM_GATEWAY (per D-12)
- Created `feed_copilot.configs.prompt` loading agent instruction via `load_agent_prompt("feed_copilot_agent")` with local fallback
- Migrated `feed_copilot.tools.base_query` from old codebase with updated import paths to `core.*` and `feed_copilot.configs.*`
- Migrated `feed_copilot.tools.helpers` verbatim (no import changes needed — typing-only)
- Added `ENV_DIFY_RAG_WORKFLOW_KEY` and `CC_DIFY_RAG_WORKFLOW_KEY` to `core.constants.constant` (D-20 delivery)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create pyproject.toml, config.py, prompt.py, and prompt file** - `16f546c` (feat)
2. **Task 2: Migrate base_query.py and helpers.py tool foundation** - `668e11d` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created/Modified

- `apps/feed_copilot/configs/__init__.py` - Empty package init
- `apps/feed_copilot/configs/config.py` - AGENT_NAME, MAX_CONCURRENT_WORKERS, all business URL constants
- `apps/feed_copilot/configs/prompt.py` - load_agent_prompt wrapper with local fallback path
- `apps/feed_copilot/prompts/agent_instruction.md` - Placeholder prompt (TODO: replace with Langfuse production version)
- `apps/feed_copilot/tools/__init__.py` - Empty placeholder (aggregated exports added in Plan 03)
- `apps/feed_copilot/tools/base_query.py` - _build_headers, get_product_listing_by_id, get_products_center_product_by_id, update_product_listing_by_id
- `apps/feed_copilot/tools/helpers.py` - extract_essential_product_listing_info, extract_essential_products_center_product_info
- `packages/core/constants/constant.py` - Added ENV_DIFY_RAG_WORKFLOW_KEY, CC_DIFY_RAG_WORKFLOW_KEY
- `conf/env/local.yaml.example` - Added product_listings, products_center, feed_service, langfuse, dify domain sections

## Decisions Made

- Dify constants (`ENV_DIFY_RAG_WORKFLOW_KEY`, `CC_DIFY_RAG_WORKFLOW_KEY`) placed in `core.constants.constant` per D-20 (deferred from Phase 2). Feed Copilot config imports them — keeping core as pure constants store, feed_copilot as business config owner.
- `local.yaml` missing feed-copilot service domain sections — updated `local.yaml.example` with template values from old feed-copilot local.yaml. The `local.yaml` (gitignored) was manually updated in the worktree for verification.
- `tools/__init__.py` is empty at this stage — Plan 03 adds aggregated exports once all tool files exist.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Added ENV_DIFY_RAG_WORKFLOW_KEY and CC_DIFY_RAG_WORKFLOW_KEY to core/constants/constant.py**
- **Found during:** Task 1 (config.py creation)
- **Issue:** Plan specified `from core.constants.constant import CC_DIFY_RAG_WORKFLOW_KEY, ENV_DIFY_RAG_WORKFLOW_KEY` but those constants did not exist in core — would cause ImportError at import time
- **Fix:** Added both constants to `packages/core/constants/constant.py` (per D-20 which deferred Dify constants to Phase 6)
- **Files modified:** packages/core/constants/constant.py
- **Verification:** Import succeeds in both config.py and verification command
- **Committed in:** 16f546c (Task 1 commit)

**2. [Rule 3 - Blocking] Added feed-copilot service domain sections to conf/env/local.yaml.example**
- **Found during:** Task 1 verification
- **Issue:** Monorepo `conf/env/local.yaml` was missing `product_listings`, `products_center`, `feed_service`, `langfuse`, `dify` sections. Config loading fails with KeyError at `DIFF_ENV_CONFIG["product_listings"]["domain"]`
- **Fix:** Added domain sections to `conf/env/local.yaml.example` and populated `conf/env/local.yaml` in worktree for verification (gitignored, not committed)
- **Files modified:** conf/env/local.yaml.example
- **Verification:** Config imports succeed with env domains
- **Committed in:** 16f546c (Task 1 commit)

---

**Total deviations:** 2 auto-fixed (2 blocking)
**Impact on plan:** Both auto-fixes unblocked Task 1 verification. No scope creep — these were prerequisite gaps from D-20 deferral.

## Known Stubs

- `apps/feed_copilot/prompts/agent_instruction.md`: placeholder prompt content with TODO comment. This is intentional — production instruction will be loaded from Langfuse in non-local environments. Local development uses this file as fallback.

## Issues Encountered

- Git worktree setup: `conf/env/local.yaml` exists only in main repo (gitignored). Worktree needed the file for verification. Created it locally in worktree (gitignored) but did not commit.

## Next Phase Readiness

- Foundation complete: config, prompt, base_query, helpers all importable
- Plan 02 can begin tool migration (product_listing_tools, products_center_tools, etc.)
- Plan 03 can aggregate tool exports in tools/__init__.py once all tool files exist

## Self-Check: PASSED

All created files verified present:
- apps/feed_copilot/configs/__init__.py — FOUND
- apps/feed_copilot/configs/config.py — FOUND
- apps/feed_copilot/configs/prompt.py — FOUND
- apps/feed_copilot/prompts/agent_instruction.md — FOUND
- apps/feed_copilot/tools/__init__.py — FOUND
- apps/feed_copilot/tools/base_query.py — FOUND
- apps/feed_copilot/tools/helpers.py — FOUND

Commits verified:
- 16f546c — FOUND
- 668e11d — FOUND

---
*Phase: 06-apps-feed-copilot*
*Completed: 2026-03-26*
