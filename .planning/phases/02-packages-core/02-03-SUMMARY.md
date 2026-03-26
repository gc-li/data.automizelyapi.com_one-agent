---
phase: 02-packages-core
plan: "03"
subsystem: configs-context
tags: [config, config_center, gcp, graceful-degradation, context, contextvars, gcs, cloud-storage]

# Dependency graph
requires:
  - phase: 02-packages-core-plan-01
    provides: core.constants.constant with CC_APP_NAME, CC_GCP_SA, PATH_GCP_SA_CREDENTIALS, USER_RESOURCE_CONTEXT_KEY, DIR_DIFF_ENV_CONFIG, ENV_API_KEY, ENV_APP, KEY_LOCAL
  - phase: 02-packages-core-plan-02
    provides: core.utils.log (LogUtil), core.utils.io (read_yaml, write_json)
provides:
  - core.configs.config_center — load_config() with lazy import + try/except graceful degradation, write_gcp_sa_credentials()
  - core.configs.config — infrastructure-only config (timeouts, GCS, LLM Gateway URL/key, app env)
  - core.utils.context — RequestContext dataclass, UserResourceContext dataclass, all getters, parse/build helpers
  - core.utils.gcs — Google Cloud Storage utilities (upload, download, list, move, delete, rename, check, metadata)
affects:
  - 03-agent-framework (imports LLM_GATEWAY_BASE_URL, RequestContext, GCS utilities)
  - 04-tools-common (RAG tools use GCS, context for organization_id)
  - 05-gateway (request context middleware uses set_request_context)
  - 06-feed-copilot (business config will extend core config; GCS used by feed tools)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "MIGRATE_ADAPT (D-18): config.py stripped to infrastructure only — timeouts, GCS, LLM Gateway URL"
    - "MIGRATE_ADAPT (D-19): config_center.py uses lazy import inside load_config() to catch ModuleNotFoundError"
    - "MIGRATE_ADAPT (D-16): context.py imports USER_RESOURCE_CONTEXT_KEY from constants not configs"
    - "MIGRATE_AS_IS (D-14): gcs.py verbatim copy with only import path prefix updated"
    - "Graceful degradation: config_center returns empty dict when config_center package unavailable"
    - "LLM Gateway API key fallback: tries LLM_GATEWAY_API_KEY env var first, falls back to legacy AM_API_KEY"

key-files:
  created:
    - packages/core/configs/__init__.py
    - packages/core/configs/config_center.py
    - packages/core/configs/config.py
    - packages/core/utils/context.py
    - packages/core/utils/gcs.py
  modified: []

key-decisions:
  - "config.py keeps only infrastructure config (D-18): all business URLs (PRODUCT_LISTINGS, PRODUCTS_CENTER, FEED_SERVICE, DIFY, LANGFUSE) removed"
  - "config_center.py uses lazy import inside try/except (D-19): from config_center import ConfigLoader moved inside load_config() so ModuleNotFoundError is caught gracefully"
  - "USER_RESOURCE_CONTEXT_KEY imported from core.constants.constant in context.py (D-16): breaks circular dependency that would occur if configs imported from utils"
  - "LLM_GATEWAY_API_KEY renamed from AM_API_KEY (D-06) with legacy fallback: os.environ.get('LLM_GATEWAY_API_KEY') or os.environ.get(ENV_API_KEY)"
  - "conf/env/local.yaml missing at execution time (gitignored): created from local.yaml.example to enable verification — Rule 3 auto-fix"

requirements-completed:
  - CORE-08
  - CORE-10
  - CORE-11

# Metrics
duration: 3min
completed: 2026-03-26
---

# Phase 02 Plan 03: Config Modules and Context/GCS Utils Migration Summary

**Config modules (config.py, config_center.py) and utils (context.py, gcs.py) migrated to packages/core/ — infrastructure-only config with graceful degradation, request context via contextvars, GCS cloud storage operations**

## Performance

- **Duration:** ~3 min
- **Started:** 2026-03-26T08:44:31Z
- **Completed:** 2026-03-26T08:47:23Z
- **Tasks:** 2
- **Files created:** 5

## Accomplishments

- config_center.py migrated with lazy import inside try/except — `from config_center import ConfigLoader` placed inside `load_config()` so unavailable package degrades gracefully to empty dict
- config.py migrated with infrastructure-only config: DEFAULT_REQUEST_TIMEOUT, DEFAULT_RETRY, DEFAULT_RETRY_TIME, GCS_PROJECT, GCS_BUCKET, LLM_GATEWAY_BASE_URL, LLM_GATEWAY_API_KEY, JSON_CONTENT_TYPE, APP_ENV — all business URLs removed
- LLM Gateway URL renamed from AIGC_URL per D-06, API key renamed with legacy AM_API_KEY fallback
- context.py migrated with USER_RESOURCE_CONTEXT_KEY imported from constants (not configs), breaking circular dependency per D-16
- All RequestContext getters, UserResourceContext dataclass, parse_user_resource_from_context_items, build_user_resource_prompt preserved verbatim
- gcs.py migrated verbatim with updated log import — all 9 GCS operations preserved

## Task Commits

Each task was committed atomically:

1. **Task 1: Create config_center.py and config.py** - `6e7f3a5` (feat)
2. **Task 2: Create context.py and gcs.py** - `d763bea` (feat)

**Plan metadata:** (docs commit — see final commit hash)

## Files Created/Modified

- `packages/core/configs/__init__.py` - Package marker with docstring
- `packages/core/configs/config_center.py` - GCP config center with try/except graceful degradation
- `packages/core/configs/config.py` - Infrastructure config only (timeouts, GCS, LLM Gateway)
- `packages/core/utils/context.py` - RequestContext with contextvars, all getters, UserResourceContext
- `packages/core/utils/gcs.py` - Google Cloud Storage utilities: upload, download, list, move, delete, rename, check, get_metadata

## Decisions Made

- config.py infrastructure-only (D-18): PRODUCT_LISTINGS, PRODUCTS_CENTER, FEED_SERVICE, DIFY, LANGFUSE configs all removed
- Lazy import in config_center.py (D-19): ConfigLoader import inside try/except for graceful degradation
- USER_RESOURCE_CONTEXT_KEY from constants not configs (D-16): prevents circular import
- LLM Gateway rename (D-06): AIGC_URL -> LLM_GATEWAY_BASE_URL, AM_API_KEY -> LLM_GATEWAY_API_KEY (with fallback)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Created conf/env/local.yaml from example for verification**
- **Found during:** Task 1 verification
- **Issue:** conf/env/local.yaml is gitignored (contains secrets); file was absent, causing FileNotFoundError when read_yaml() attempted to load it for config.py verification
- **Fix:** Copied conf/env/local.yaml.example to conf/env/local.yaml — example already contains the required nested gcs/aigc sections needed by config.py
- **Files modified:** conf/env/local.yaml (untracked, gitignored)
- **Commit:** N/A (gitignored file, not committed)

## Issues Encountered

None — all modules imported cleanly. Config center gracefully degraded with ModuleNotFoundError as expected in local development.

## User Setup Required

None — local.yaml was auto-created from example. For production deployment, conf/env/local.yaml must be populated with actual service credentials.

## Next Phase Readiness

- All config and context modules available via `core.configs.*` and `core.utils.context`, `core.utils.gcs`
- config_center degrades gracefully without network/GCP access
- config.py provides LLM_GATEWAY_BASE_URL and GCS_PROJECT for Phase 03 agent-framework and Phase 04 tools-common
- RequestContext ready for Phase 05 gateway middleware to populate per-request
- GCS utilities ready for Phase 04 tools-common RAG operations

---
*Phase: 02-packages-core*
*Completed: 2026-03-26*

## Self-Check: PASSED

- FOUND: packages/core/configs/__init__.py
- FOUND: packages/core/configs/config_center.py
- FOUND: packages/core/configs/config.py
- FOUND: packages/core/utils/context.py
- FOUND: packages/core/utils/gcs.py
- FOUND commit: 6e7f3a5 feat(02-03): create configs module with config.py and config_center.py
- FOUND commit: d763bea feat(02-03): create context.py and gcs.py utility modules
