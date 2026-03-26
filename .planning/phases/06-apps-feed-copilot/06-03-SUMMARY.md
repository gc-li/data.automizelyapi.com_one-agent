---
phase: 06-apps-feed-copilot
plan: "03"
subsystem: apps/feed_copilot
tags: [migration, tools, services, routers, llm, products-center, recommend]
dependency_graph:
  requires: ["06-01"]
  provides: ["FC-06", "FC-07", "FC-08", "FC-12"]
  affects: ["06-04"]
tech_stack:
  added: []
  patterns:
    - "AigcClient -> LLMGatewayClient rename (import path + usage)"
    - "jsonable_encoder -> resp.model_dump() (D-13 pattern)"
    - "agent_framework.configs.langfuse/prompt_loader for recommend tools"
key_files:
  created:
    - apps/feed_copilot/tools/products_center_tools.py
    - apps/feed_copilot/tools/products_center_update_tools.py
    - apps/feed_copilot/tools/product_listing_recommend_tools.py
    - apps/feed_copilot/services/__init__.py
    - apps/feed_copilot/services/recommend_service.py
    - apps/feed_copilot/routers/__init__.py
    - apps/feed_copilot/routers/recommend_router.py
  modified: []
decisions:
  - "AigcClient fully renamed to LLMGatewayClient in product_listing_recommend_tools (both import and usage site)"
  - "jsonable_encoder removed from recommend_service; resp.model_dump() used instead (D-13 compliance)"
  - "routers/__init__.py exports recommend_router eagerly for Plan 04 consumption"
  - "newrelic.agent.function_trace() decorator preserved in recommend_service (agent_framework has newrelic dep)"
metrics:
  duration: "~10 minutes"
  completed_date: "2026-03-26"
  tasks_completed: 2
  files_created: 7
---

# Phase 6 Plan 3: Remaining Tool Files and Recommend Endpoint Summary

Migrated 3 remaining tool files plus the standalone recommend-attributes REST endpoint (service + router), completing all 8 tool files and the recommend endpoint ready for router registration in Plan 04.

## What Was Built

**Task 1: Three Tool File Migrations**

- `products_center_tools.py` — 4 query functions for collections, consolidate/bundled rules, product detail. Import paths updated from bare module names to `core.*` and `feed_copilot.*` prefixes.
- `products_center_update_tools.py` — 4 create/update functions for collections and listing rules. Same import path migration pattern.
- `product_listing_recommend_tools.py` — Special migration: `AigcClient` renamed to `LLMGatewayClient` (both import and `_call_llm_and_parse` body), langfuse/prompt_loader moved to `agent_framework.configs.*`.

**Task 2: Recommend Service and Router**

- `services/__init__.py` — Empty package init.
- `services/recommend_service.py` — `RecommendService.do_service` with `@newrelic.agent.function_trace()`. Key change: `jsonable_encoder(resp)` replaced with `resp.model_dump()` per D-13.
- `routers/__init__.py` — Exports `recommend_router` for Plan 04 to register with gateway.
- `routers/recommend_router.py` — `POST /feed-copilot/admin/v1/recommend-attributes` with `RouteExceptionHandler`.

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| AigcClient fully renamed to LLMGatewayClient | Old client name gone from entire feed_copilot package; consistent with D-16 |
| jsonable_encoder removed from recommend_service | D-13 compliance: no FastAPI encoder in business logic; Pydantic model_dump() is sufficient |
| routers/__init__.py uses eager import | No circular imports; pattern consistent with other package __init__.py files in this codebase |
| newrelic decorator preserved | agent_framework pyproject.toml includes newrelic>=10.0 dep (decided in Phase 03) |

## Deviations from Plan

None - plan executed exactly as written.

## Verification

- `grep -r 'AigcClient' apps/feed_copilot/` returns empty (old client name gone)
- `grep -r 'jsonable_encoder' apps/feed_copilot/` returns empty (D-13 pattern applied)
- All 7 files created with correct import paths per plan specifications
- `products_center_tools.py` contains `from core.clients.http_client import HttpClient` and `from feed_copilot.configs.config import`
- `product_listing_recommend_tools.py` contains `from core.clients.llm_gateway_client import LLMGatewayClient` and `LLMGatewayClient.get_chat_completions`
- `recommend_service.py` contains `resp.model_dump()` and `newrelic.agent.function_trace`
- `recommend_router.py` contains `/feed-copilot/admin/v1/recommend-attributes`

## Known Stubs

None.

## Self-Check: PASSED

Files created:
- FOUND: apps/feed_copilot/tools/products_center_tools.py
- FOUND: apps/feed_copilot/tools/products_center_update_tools.py
- FOUND: apps/feed_copilot/tools/product_listing_recommend_tools.py
- FOUND: apps/feed_copilot/services/__init__.py
- FOUND: apps/feed_copilot/services/recommend_service.py
- FOUND: apps/feed_copilot/routers/__init__.py
- FOUND: apps/feed_copilot/routers/recommend_router.py

Commits:
- FOUND: 2d217e7 (Task 1 - 3 tool files)
- FOUND: 747d009 (Task 2 - services + routers)
