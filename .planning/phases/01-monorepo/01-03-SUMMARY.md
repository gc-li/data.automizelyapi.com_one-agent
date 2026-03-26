---
phase: 01-monorepo
plan: 03
subsystem: infra
tags: [pre-commit, ruff, mypy, poetry, toolchain]

# Dependency graph
requires:
  - 01-01 (root pyproject.toml with ruff/mypy tool config)
  - 01-02 (monorepo directory structure)
provides:
  - .pre-commit-config.yaml with ruff lint, ruff-format, mypy hooks
  - Validated poetry install (all 5 workspace members resolve)
  - All workspace packages importable
  - poetry.lock committed for reproducible builds
affects:
  - All subsequent phases (code quality enforcement active from this point)

# Tech tracking
tech-stack:
  added:
    - pre-commit (>=4.0,<5.0) hook framework
    - ruff-pre-commit v0.8.6 (lint + format via pre-commit)
    - mirrors-mypy v1.13.0 (type checking via pre-commit)
    - pre-commit-hooks v4.6.0 (standard file checks)
  patterns:
    - ruff replaces isort + black + flake8 (single tool for lint, import sort, format)
    - Pre-commit hooks scoped to ^(packages|apps)/ for monorepo structure
    - mypy configured via pyproject.toml (--config-file=pyproject.toml)
    - Placeholder directories use .gitkeep (not __init__.py) to avoid invalid package name errors

key-files:
  created:
    - .pre-commit-config.yaml
    - apps/sub-agent-2/.gitkeep
    - apps/sub-agent-3/.gitkeep
    - poetry.lock
  modified:
    - apps/sub-agent-2/__init__.py (deleted)
    - apps/sub-agent-3/__init__.py (deleted)
    - .planning/config.json (end-of-file-fixer added trailing newline)

key-decisions:
  - "ruff replaces isort+black+flake8 — one tool handles lint, import sort, and formatting"
  - "Pre-commit hook file scope set to ^(packages|apps)/ not bare app/ from reference"
  - "Placeholder sub-agent directories use .gitkeep not __init__.py — hyphenated dir names are not valid Python package names"

patterns-established:
  - "Use .gitkeep for placeholder directories that are not Python packages"
  - "Pre-commit hooks auto-fix files during commit (ruff --fix)"

requirements-completed: [MONO-03]

# Metrics
duration: 5min
completed: 2026-03-26
---

# Phase 1 Plan 03: Pre-commit Hooks and Monorepo Validation Summary

**Pre-commit config with ruff lint/format and mypy hooks; poetry install verified with all 5 workspace members importable and poetry.lock committed**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-03-26T07:49:07Z
- **Completed:** 2026-03-26T07:54:05Z
- **Tasks:** 2
- **Files modified:** 4 created, 2 deleted, 1 modified

## Accomplishments

- `.pre-commit-config.yaml` with modernized toolchain: ruff (lint+fix), ruff-format, mypy — replacing isort, black, flake8 from reference
- Standard file checks from pre-commit-hooks v4.6.0 (updated from v4.3.0 in reference)
- `poetry install` succeeded with all 165 dependencies resolved under Python 3.12
- All 5 workspace members importable: `one_agent_core`, `one_agent_framework`, `one_agent_tools_common`, `one_agent_gateway`, `one_agent_feed_copilot`
- `pre-commit run --all-files` passes cleanly: all hooks pass (ruff, ruff-format, mypy, file checks)
- `poetry.lock` committed for reproducible builds

## Task Commits

Each task was committed atomically:

1. **Task 1: Create pre-commit configuration** - `0630c65` (chore)
2. **Task 2: Validate poetry install and pre-commit config** - `1815fb0` (chore)

## Files Created/Modified

- `.pre-commit-config.yaml` - Pre-commit hooks: pre-commit-hooks v4.6.0, ruff-pre-commit v0.8.6, mirrors-mypy v1.13.0
- `apps/sub-agent-2/.gitkeep` - Replaces invalid `__init__.py` in placeholder directory
- `apps/sub-agent-3/.gitkeep` - Replaces invalid `__init__.py` in placeholder directory
- `poetry.lock` - Locked dependency tree for reproducible builds (165 packages)
- `.planning/config.json` - Trailing newline added by end-of-file-fixer hook

## Decisions Made

- Removed duplicate hooks from reference: `check-case-conflict` and `debug-statements` appeared twice
- Removed `fix-encoding-pragma` (--remove) — not needed for Python 3.11+ (UTF-8 default)
- Removed `forbid-new-submodules` — not applicable to monorepo
- Removed `yesqa`, `isort`, `black`, `flake8` — all replaced by `ruff`
- All Python hooks scoped to `^(packages|apps)/` matching the monorepo layout
- `mypy` uses `--config-file=pyproject.toml` to pick up `[tool.mypy]` from root config

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Remove __init__.py from placeholder sub-agent directories**
- **Found during:** Task 2 (pre-commit run --all-files)
- **Issue:** `apps/sub-agent-2/__init__.py` and `apps/sub-agent-3/__init__.py` contained module stubs but hyphenated directory names are not valid Python package names. `ruff` raised N999 "Invalid module name: 'sub-agent-2'" and `mypy` raised "sub-agent-2 is not a valid Python package name"
- **Fix:** Deleted `__init__.py` files from both placeholder directories and replaced with `.gitkeep` to preserve git tracking
- **Files modified:** `apps/sub-agent-2/__init__.py` (deleted), `apps/sub-agent-3/__init__.py` (deleted), `apps/sub-agent-2/.gitkeep` (created), `apps/sub-agent-3/.gitkeep` (created)
- **Committed in:** 1815fb0 (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Required for pre-commit hooks to pass cleanly. No scope creep.

## Issues Encountered

- Placeholder `apps/sub-agent-2` and `apps/sub-agent-3` directories had `__init__.py` files from Plan 01, but hyphenated directory names are invalid Python package names causing ruff N999 and mypy errors. Resolved by replacing with `.gitkeep`.

## Known Stubs

None — this plan creates configuration and tooling only, no stub data flows.

## User Setup Required

None — all tooling is self-contained in the repository.

## Next Phase Readiness

- Pre-commit hooks active and passing — code quality enforcement ready for all subsequent phases
- `poetry install` validated — development environment fully functional
- Monorepo Phase 01 complete — ready for Phase 02 (packages/core implementation)

## Self-Check: PASSED

All files verified present:
- FOUND: .planning/phases/01-monorepo/01-03-SUMMARY.md
- FOUND: .pre-commit-config.yaml
- FOUND: poetry.lock
- FOUND: 0630c65 (Task 1 commit)
- FOUND: 1815fb0 (Task 2 commit)

---
*Phase: 01-monorepo*
*Completed: 2026-03-26*
