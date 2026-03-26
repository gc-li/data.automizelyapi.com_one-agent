---
phase: 02-packages-core
plan: "04"
subsystem: packages/core/clients
tags:
  - http-client
  - llm-gateway
  - migration
  - packages-core
dependency_graph:
  requires:
    - 02-01  # core package scaffold
    - 02-03  # configs and config_center
  provides:
    - packages/core/clients/http_client.py
    - packages/core/clients/llm_gateway_client.py
    - packages/core/__init__.py (with version)
  affects:
    - All apps and packages that make HTTP calls (consumers of HttpClient/LLMGatewayClient)
tech_stack:
  added: []
  patterns:
    - MIGRATE_AS_IS for HttpClient (import path update only)
    - MIGRATE_ADAPT for LLMGatewayClient (AigcClient->LLMGatewayClient, env var renames)
    - ruff auto-fix for import sorting (I001) and f-string modernization (UP032)
key_files:
  created:
    - packages/core/clients/__init__.py
    - packages/core/clients/http_client.py
    - packages/core/clients/llm_gateway_client.py
  modified:
    - packages/core/__init__.py
decisions:
  - ruff --fix applied to clients/: I001 import block sorting and UP032 f-string conversion are style-only, no behavior change
key_decisions:
  - "ruff --fix on clients/: auto-fix I001/UP032 (import sort + f-strings) — style-only, preserves all logic"
metrics:
  duration: "154 seconds"
  completed: "2026-03-26"
  tasks_completed: 2
  files_created: 3
  files_modified: 1
---

# Phase 02 Plan 04: HTTP Client and LLM Gateway Client Migration Summary

HTTP and LLM Gateway clients migrated to packages/core/clients/ with import path updates and class/variable renames; packages/core package is now fully functional.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create HTTP client and LLM Gateway client | f0c752c | packages/core/clients/__init__.py, http_client.py, llm_gateway_client.py |
| 2 | Update root __init__.py and run full package validation | 1ad51e6 | packages/core/__init__.py, ruff fixes to clients/ |

## What Was Built

- `packages/core/clients/__init__.py` — package init
- `packages/core/clients/http_client.py` — MIGRATE_AS_IS from `app/clients/http_client.py`. Only change: import path from `configs.config` to `core.configs.config`. All 5 methods preserved with exact signatures, docstrings, retry logic, and `@newrelic.agent.function_trace()` decorators.
- `packages/core/clients/llm_gateway_client.py` — MIGRATE_ADAPT from `app/clients/aigc_client.py`. Renames: `AigcClient` -> `LLMGatewayClient`, `AIGC_URL` -> `LLM_GATEWAY_BASE_URL`, `AM_API_KEY` -> `LLM_GATEWAY_API_KEY`. Import paths updated to `core.*`. HTTP header key `KEY_AM_API_KEY = "am-api-key"` unchanged (it's the wire header name, not the env var). Streaming method uses `requests.post` directly (kept as-is per D-05).
- `packages/core/__init__.py` updated with `__version__ = "0.1.0"` and full package docstring.

## Verification Results

All Phase 2 ROADMAP success criteria met:

```
SC1: from core.clients.http_client import HttpClient        -> OK
SC2: from core.clients.llm_gateway_client import LLMGatewayClient -> OK
SC3: RequestContext(organization_id='test').is_valid()      -> OK
SC4: grep -r "feed_copilot" packages/core/                 -> OK (no matches)
SC5: grep -r "from apps." packages/core/                   -> OK (no matches)
```

Full import chain: all 15 modules importable — clients, constants, business_code, http_code, exceptions, schemas, utils (context, log, cpu, io, header, gcs), configs.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Lint] Applied ruff --fix to packages/core/clients/**

- **Found during:** Task 2 (ruff check step)
- **Issue:** 17 ruff errors in http_client.py and llm_gateway_client.py — I001 (import block unsorted) and UP032 (format() calls instead of f-strings). All marked fixable.
- **Fix:** Ran `poetry run ruff check packages/core/clients/ --fix` — zero errors remaining. Style-only changes, no logic altered.
- **Files modified:** packages/core/clients/http_client.py, packages/core/clients/llm_gateway_client.py
- **Commit:** 1ad51e6

## Known Stubs

None — all modules are fully wired. `LLM_GATEWAY_API_KEY` and `LLM_GATEWAY_BASE_URL` read from environment/config at import time (expected to be None in local dev without env vars set; this is normal operation).

## Self-Check: PASSED
