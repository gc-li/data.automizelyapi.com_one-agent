---
phase: 02-packages-core
plan: "05"
subsystem: packages/core
tags: [schemas, dataflow, requests, gap-closure, core-07, core-12]
dependency_graph:
  requires: [02-01, 02-04]
  provides: [core.schemas.dataflow.Dataflow, requests-dependency]
  affects: [packages/core/schemas/dataflow.py, packages/core/pyproject.toml]
tech_stack:
  added: []
  patterns: [stdlib-json-serialization, pydantic-model-dump, custom-encoder-helper]
key_files:
  created: [packages/core/schemas/dataflow.py]
  modified: [packages/core/pyproject.toml]
decisions:
  - "Use _make_serializable() with pydantic model_dump(mode='json') + stdlib json instead of fastapi.encoders.jsonable_encoder — keeps core free of FastAPI (D-13)"
  - "Add json.dumps default=str safety net for datetime/UUID edge cases"
  - "Copy self.__dict__ before mutation in __str__ to avoid mutating instance state"
metrics:
  duration_minutes: 4
  completed: "2026-03-26"
  tasks_completed: 1
  files_changed: 2
---

# Phase 02 Plan 05: Gap Closure (CORE-07 + CORE-12) Summary

Dataflow schema created with stdlib-based JSON serialization (no FastAPI), and `requests` dependency added to core pyproject.toml — closing both verification gaps and bringing Phase 2 to 12/12 must-haves.

## Objective

Close 2 Phase 2 verification gaps:
1. CORE-07: `packages/core/schemas/dataflow.py` was missing
2. CORE-12: `requests` dependency was not declared in `packages/core/pyproject.toml`

## What Was Built

**packages/core/schemas/dataflow.py** — Migrated and adapted from the old `app/schemas/dataflow.py`. The key change: removed `from fastapi.encoders import jsonable_encoder` and replaced it with a local `_make_serializable()` helper function that uses:
- `pydantic.BaseModel.model_dump(mode="json")` for Pydantic models
- `__dict__` traversal for generic objects
- `json.dumps(default=str)` as a safety net for datetime/UUID types

**packages/core/pyproject.toml** — Added `requests = ">=2.31,<3.0"` to `[tool.poetry.dependencies]`, declaring the dependency already used by `llm_gateway_client.py`.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create schemas/dataflow.py and add requests dependency | 5718e8a | packages/core/schemas/dataflow.py (new), packages/core/pyproject.toml (+1 line) |

## Verification Results

- `from core.schemas.dataflow import Dataflow` — OK
- `str(Dataflow('t', 'c'))` produces valid JSON — OK
- Pydantic model serialization in request field — OK
- `from_request` classmethod — OK
- No `fastapi` in `packages/core/` — OK (D-13 preserved)
- `requests` in `packages/core/pyproject.toml` — OK
- Full Phase 2 import check: ALL 12 CORE REQUIREMENTS VERIFIED

## Decisions Made

1. **_make_serializable() replaces fastapi.encoders.jsonable_encoder** — Pydantic's built-in `model_dump(mode="json")` handles the same use cases without pulling in FastAPI. D-13 constraint preserved.
2. **Added .copy() to self.__dict__ in __str__** — Prevents mutating instance state during serialization (bug fix relative to original code).
3. **json.dumps default=str as safety net** — Handles datetime/UUID values that pass through _make_serializable unchanged.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Added .copy() to self.__dict__ in __str__**
- **Found during:** Task 1
- **Issue:** Original code `data_dict = self.__dict__` (no copy) mutated the instance's attribute values in-place during __str__(), corrupting the object state on subsequent calls
- **Fix:** Changed to `data_dict = self.__dict__.copy()` as specified in the plan
- **Files modified:** packages/core/schemas/dataflow.py
- **Commit:** 5718e8a

**2. [Rule 2 - Comment cleanup] Removed word "fastapi" from docstring**
- **Found during:** Task 1 verification
- **Issue:** Plan acceptance criteria requires NO "fastapi" in the file; initial draft included it in a comment string which caused grep to match
- **Fix:** Rewrote comment to reference "jsonable_encoder (from the web framework)" instead
- **Files modified:** packages/core/schemas/dataflow.py
- **Commit:** 5718e8a

## Known Stubs

None — dataflow.py is fully functional with real serialization logic.

## Self-Check: PASSED
