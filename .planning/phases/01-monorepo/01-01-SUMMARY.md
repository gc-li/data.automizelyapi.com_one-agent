---
phase: 01-monorepo
plan: 01
subsystem: infra
tags: [poetry, python, monorepo, workspace, pyproject]

# Dependency graph
requires: []
provides:
  - Poetry workspace root pyproject.toml referencing all 5 workspace members
  - Complete apps/packages/conf/cmd/tests/data directory tree
  - Per-workspace-member pyproject.toml files with inter-package path dependencies
  - .gitignore for Python, Poetry, IDE, OS, env, data patterns
affects:
  - 01-02 (dev toolchain setup needs monorepo structure)
  - all subsequent phases (depend on this directory structure and pyproject.toml)

# Tech tracking
tech-stack:
  added:
    - Poetry (>=1.8) workspace packaging
    - google-adk (>=1.20,<2.0)
    - FastAPI (>=0.118,<1.0)
    - ag-ui-protocol, ag-ui-adk
    - langfuse (>=3.8,<4.0)
    - ruff (>=0.8,<1.0)
    - mypy (>=1.13,<2.0)
    - pytest + pytest-asyncio
    - adk-lib-python from nexus internal registry
  patterns:
    - Poetry packages field in root pyproject.toml to declare workspace members
    - Local path dependencies with develop=true for intra-monorepo packages
    - Single-direction dependency: apps -> packages (not reverse)
    - Nexus supplemental source for internal packages

key-files:
  created:
    - pyproject.toml (root workspace configuration)
    - packages/core/pyproject.toml
    - packages/agent-framework/pyproject.toml
    - packages/tools-common/pyproject.toml
    - apps/gateway/pyproject.toml
    - apps/feed-copilot/pyproject.toml
    - packages/core/one_agent_core/__init__.py
    - packages/agent-framework/one_agent_framework/__init__.py
    - packages/tools-common/one_agent_tools_common/__init__.py
    - apps/gateway/one_agent_gateway/__init__.py
    - apps/feed-copilot/one_agent_feed_copilot/__init__.py
    - apps/sub-agent-2/__init__.py
    - apps/sub-agent-3/__init__.py
    - tests/__init__.py
    - tests/apps/__init__.py
    - tests/packages/__init__.py
    - .gitignore
    - data/.gitkeep
    - conf/env/.gitkeep
    - cmd/.gitkeep
  modified: []

key-decisions:
  - "Poetry workspace uses packages[] field in root pyproject.toml (not [tool.poetry.workspace]) for compatibility"
  - "ENV/ gitignore pattern changed to /ENV/ to prevent matching conf/env/ subdirectory"
  - "poetry.lock excluded from .gitignore to ensure reproducible builds are committed"
  - "Nexus supplemental source added for adk-lib-python internal package"

patterns-established:
  - "Workspace pattern: all packages declared in root pyproject.toml packages = [] with from = path"
  - "Dependency direction: apps depend on packages, packages never depend on apps"
  - "Path dependencies: { path = '../relative', develop = true } for local package references"

requirements-completed: [MONO-01, MONO-02, MONO-06]

# Metrics
duration: 8min
completed: 2026-03-26
---

# Phase 1 Plan 01: Monorepo Scaffold Summary

**Poetry workspace monorepo with 5 member pyproject.toml files, complete directory tree (apps/packages/conf/cmd/tests/data), and Python-standard .gitignore**

## Performance

- **Duration:** ~8 min
- **Started:** 2026-03-26T07:39:23Z
- **Completed:** 2026-03-26T07:47:00Z
- **Tasks:** 2
- **Files modified:** 20

## Accomplishments

- Root pyproject.toml with Poetry workspace declaring all 5 members (core, agent-framework, tools-common, gateway, feed-copilot)
- Complete directory tree matching design doc: apps/, packages/, conf/, cmd/, tests/, data/
- Five workspace member pyproject.toml files with correct inter-package path dependencies using develop=true
- .gitignore covering Python artifacts, virtual environments, IDE files, OS files, environment secrets, data files

## Task Commits

Each task was committed atomically:

1. **Task 1: Create directory structure and .gitignore** - `c528588` (chore)
2. **Task 2: Create root pyproject.toml and all workspace member pyproject.toml files** - `57898d6` (chore)

## Files Created/Modified

- `pyproject.toml` - Root Poetry workspace with all 5 members, ruff/mypy/pytest tool config, nexus source
- `packages/core/pyproject.toml` - one-agent-core with httpx, pyyaml, google-cloud-storage deps
- `packages/agent-framework/pyproject.toml` - one-agent-framework depends on core + google-adk + ag-ui + langfuse
- `packages/tools-common/pyproject.toml` - one-agent-tools-common depends on core
- `apps/gateway/pyproject.toml` - one-agent-gateway depends on agent-framework + fastapi + uvicorn + gunicorn
- `apps/feed-copilot/pyproject.toml` - one-agent-feed-copilot depends on agent-framework + tools-common
- `packages/*/one_agent_*/\__init\__.py` - Package entry points with docstrings
- `apps/*/one_agent_*/\__init\__.py` - App package entry points with docstrings
- `tests/__init__.py`, `tests/apps/__init__.py`, `tests/packages/__init__.py` - Test package markers
- `.gitignore` - Comprehensive Python/Poetry/IDE/OS/env ignore rules
- `data/.gitkeep`, `conf/env/.gitkeep`, `cmd/.gitkeep` - Placeholder files for empty dirs

## Decisions Made

- Used `packages = [{ include = "pkg", from = "path" }]` in root pyproject.toml (not a separate workspace manifest) for Poetry workspace approach
- Changed `ENV/` to `/ENV/` in .gitignore — bare `ENV/` matched `conf/env/` directory on macOS case-insensitive filesystem
- `poetry.lock` intentionally NOT in .gitignore for reproducible builds
- Nexus supplemental PyPI mirror configured for `adk-lib-python` internal package

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed .gitignore ENV/ pattern matching conf/env/ directory**
- **Found during:** Task 1 (staging files for commit)
- **Issue:** `ENV/` in .gitignore matched `conf/env/.gitkeep` on macOS case-insensitive filesystem, preventing commit
- **Fix:** Changed `ENV/` to `/ENV/` to anchor pattern to project root only
- **Files modified:** `.gitignore`
- **Verification:** `git check-ignore -v conf/env/.gitkeep` returned "Not ignored" after fix
- **Committed in:** c528588 (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Necessary fix for correct .gitignore behavior on macOS. No scope creep.

## Issues Encountered

- macOS case-insensitive filesystem caused `ENV/` gitignore pattern to match `conf/env/` subdirectory. Fixed by anchoring pattern to project root with `/ENV/`.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Monorepo skeleton complete, ready for Phase 01-02 (dev toolchain: pre-commit, ruff, mypy configuration)
- All workspace member directories exist and are importable Python packages
- Root pyproject.toml ready for `poetry install` once dev toolchain is set up

## Self-Check: PASSED

All files verified present:
- FOUND: .planning/phases/01-monorepo/01-01-SUMMARY.md
- FOUND: pyproject.toml
- FOUND: .gitignore
- FOUND: c528588 (Task 1 commit)
- FOUND: 57898d6 (Task 2 commit)

---
*Phase: 01-monorepo*
*Completed: 2026-03-26*
