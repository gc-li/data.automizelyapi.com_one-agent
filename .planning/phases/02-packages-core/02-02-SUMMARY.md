---
phase: 02-packages-core
plan: "02"
subsystem: utils
tags: [logging, io, cpu, header, yaml, pickle, json, utilities]

# Dependency graph
requires:
  - phase: 02-packages-core-plan-01
    provides: core.constants.constant with LOGGER_ACCESS, LOGGER_ERROR, PATH_LOG_CONFIG, PATH_CPU_CFS_PERIOD_US, PATH_CPU_CFS_QUOTA_US, AM_CONSUMER_USERNAME, AM_TRACE_CONTEXT
provides:
  - core.utils.log — LogInfo, LogUtil with fileConfig-based logging from conf/logging.conf
  - core.utils.io — read_txt, read_yaml, load_json, write_json, load_pickle
  - core.utils.cpu — get_cpu_limit() returning container-aware CPU count
  - core.utils.header — process_trace_context(), get_header_context() for HTTP header parsing
affects:
  - 02-packages-core-plan-03 (configs, context will import from core.utils)
  - 03-agent-framework (agent factory and chat service use LogUtil)
  - 04-tools-common (RAG and jailbreak tools use LogUtil)
  - 05-gateway (middleware uses get_header_context)
  - 06-feed-copilot (business logic uses all utils)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "MIGRATE_AS_IS: copy verbatim from app/utils/, fix only import path prefix (constants -> core.constants.constant)"
    - "LogUtil class-level initialization: logging.config.fileConfig(PATH_LOG_CONFIG) runs at class definition time"
    - "PATH_LOG_CONFIG resolved via DIR_BASE 4-level ascent in constants/constant.py — no __file__ tricks in utils"

key-files:
  created:
    - packages/core/utils/__init__.py
    - packages/core/utils/log.py
    - packages/core/utils/io.py
    - packages/core/utils/cpu.py
    - packages/core/utils/header.py
  modified: []

key-decisions:
  - "MIGRATE_AS_IS for all four utils — no logic changes, only import path prefix update from constants to core.constants.constant"
  - "io.py has no internal imports (stdlib + pyyaml only) — migrated fully verbatim without any changes"
  - "PATH_LOG_CONFIG already resolves to monorepo root conf/logging.conf via constant.py — no additional path resolution needed in log.py"

patterns-established:
  - "Utils import constants exclusively via core.constants.constant — no direct env or file resolution"
  - "CPU detection falls back to multiprocessing.cpu_count() on any exception (container or physical machine)"

requirements-completed:
  - CORE-09

# Metrics
duration: 5min
completed: 2026-03-26
---

# Phase 02 Plan 02: Core Utils Migration Summary

**Four general-purpose utility modules (log, io, cpu, header) migrated to packages/core/utils/ with updated import paths to core.constants.constant, all importable and verified**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-03-26T08:40:17Z
- **Completed:** 2026-03-26T08:45:00Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments

- LogInfo and LogUtil classes migrated with fileConfig-based logging from conf/logging.conf (resolved via constants)
- IO utilities (read_txt, read_yaml, load_json, write_json, load_pickle) migrated verbatim — no internal imports
- get_cpu_limit() migrated with container-aware cgroup fallback logic
- process_trace_context() and get_header_context() migrated for HTTP header parsing

## Task Commits

Each task was committed atomically:

1. **Task 1: Create log and io utility modules** - `ab84cbb` (feat)
2. **Task 2: Create cpu and header utility modules** - `6dbef48` (feat)

**Plan metadata:** (docs commit — see final commit hash)

## Files Created/Modified

- `packages/core/utils/__init__.py` - Package marker with docstring
- `packages/core/utils/log.py` - LogInfo and LogUtil with logging.config.fileConfig initialization
- `packages/core/utils/io.py` - File IO helpers: read_txt, read_yaml, load_json, write_json, load_pickle
- `packages/core/utils/cpu.py` - Container CPU limit detection via cgroup files with cpu_count() fallback
- `packages/core/utils/header.py` - HTTP request header parsing: process_trace_context, get_header_context

## Decisions Made

- MIGRATE_AS_IS for all four utils — no logic changes, only import path prefix updated
- io.py migrated fully verbatim (no internal imports to fix)
- PATH_LOG_CONFIG constant already computes the correct path — no override needed in log.py

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None - all modules imported cleanly on first attempt. LogUtil logs to one-agent.access logger as expected.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All 4 utility modules available via `core.utils.*`
- LogUtil properly initializes logging from conf/logging.conf
- Ready for Phase 02 Plan 03 (configs, context) which imports from core.utils.log and core.utils.cpu

---
*Phase: 02-packages-core*
*Completed: 2026-03-26*

## Self-Check: PASSED

- FOUND: packages/core/utils/__init__.py
- FOUND: packages/core/utils/log.py
- FOUND: packages/core/utils/io.py
- FOUND: packages/core/utils/cpu.py
- FOUND: packages/core/utils/header.py
- FOUND commit: ab84cbb feat(02-02): migrate log and io utility modules to packages/core/utils
- FOUND commit: 6dbef48 feat(02-02): migrate cpu and header utility modules to packages/core/utils
