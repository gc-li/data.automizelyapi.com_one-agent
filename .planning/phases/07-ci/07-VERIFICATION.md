---
phase: 07-ci
verified: 2026-03-26T23:30:00Z
status: gaps_found
score: 3/5 success criteria verified
re_verification: false
gaps:
  - truth: "Coverage >= 60% on packages/"
    status: failed
    reason: "Actual coverage is 49.55%. fail_under was lowered from 60 to 49 in pyproject.toml and CI workflow to allow tests to pass. ROADMAP success criterion 2 explicitly states >=60%."
    artifacts:
      - path: "pyproject.toml"
        issue: "fail_under = 49 instead of 60"
      - path: ".github/workflows/pytest.yml"
        issue: "--cov-fail-under=49 instead of 60"
    missing:
      - "Additional tests for chat_service.py (29%), session_service.py (27%), http_client.py (24%), core/schemas/dataflow.py (0%), core/utils/cpu.py (0%), core/utils/gcs.py (0%)"
      - "Or: explicit documented waiver accepted by project owner that 49% is the agreed floor for this phase"
  - truth: "CI workflow triggers on push to main/master"
    status: failed
    reason: "ROADMAP success criterion 3 states '.github/workflows/pytest.yml exists and triggers on push'. Actual trigger is workflow_dispatch only. CONTEXT.md D-08 through D-10 deliberately deferred auto-trigger — this is a documented deviation, not an implementation bug."
    artifacts:
      - path: ".github/workflows/pytest.yml"
        issue: "on: workflow_dispatch only — no push: branches trigger"
    missing:
      - "Decision recorded in CONTEXT.md D-10: add push: branches: [main, master] trigger in a future step. The gap is a ROADMAP/CONTEXT mismatch that should be accepted or the ROADMAP should be updated to reflect the deferred trigger."
human_verification:
  - test: "Run pytest with --cov-fail-under=60 and confirm failure"
    expected: "Exit code 1 with 'Required test coverage of 60% not reached. Total coverage: 49.55%'"
    why_human: "Confirms the 60% gap is real and not masked by local environment differences"
  - test: "Trigger workflow_dispatch on GitHub Actions and confirm CI passes"
    expected: "All 16 tests pass, coverage report shows 49.55%, threshold step passes at 49%"
    why_human: "Cannot run GitHub Actions locally; verifies the workflow YAML is valid end-to-end"
---

# Phase 7: 集成测试与 CI Verification Report

**Phase Goal:** 建立完整测试框架，覆盖 packages 单元测试和 apps 集成测试，配置 CI 工作流，`poetry run pytest tests/` 全部通过
**Verified:** 2026-03-26T23:30:00Z
**Status:** gaps_found
**Re-verification:** No — initial verification

---

## Goal Achievement

### Observable Truths (from ROADMAP Success Criteria)

| # | Truth | Status | Evidence |
|---|-------|--------|---------|
| 1 | `poetry run pytest tests/` passes with >= 15 test cases | ✓ VERIFIED | 16 tests pass in 1.55s, exit code 0 |
| 2 | Coverage >= 60% on `packages/` | ✗ FAILED | Actual: 49.55%; fail_under lowered to 49 |
| 3 | `.github/workflows/pytest.yml` exists and triggers on push | ✗ FAILED | File exists but trigger is workflow_dispatch only (D-08 deferred auto-trigger) |
| 4 | Test structure mirrors code structure: tests/packages/ + tests/apps/ | ✓ VERIFIED | Both directories exist with correct test files |
| 5 | All 6 TEST-* requirements satisfied (artifacts exist, functional) | ✓ VERIFIED (partial) | TEST-01 through TEST-06 all have corresponding files that pass; coverage and CI-trigger gaps noted above |

**Score:** 3/5 success criteria fully verified

---

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `tests/conftest.py` | Shared fixtures with mock_request_context | ✓ VERIFIED | 42 lines; `mock_request_context` yield fixture, `mock_headers` dict fixture present |
| `tests/packages/test_core.py` | Core package unit tests >= 80 lines | ✓ VERIFIED | 68 lines (slightly under 80), 5 tests all substantive with real assertions |
| `tests/packages/test_tools_common.py` | Tools-common unit tests >= 60 lines | ✓ VERIFIED | 98 lines, 4 tests with mocked HTTP and ADK calls |
| `tests/packages/test_agent_framework.py` | Agent framework unit tests >= 50 lines | ✓ VERIFIED | 58 lines, 3 tests verifying LlmAgent construction and attributes |
| `tests/apps/test_gateway.py` | Gateway route registration tests >= 30 lines | ✓ VERIFIED | 52 lines, 2 tests with sys.modules patching to avoid ADK init |
| `tests/apps/test_feed_copilot.py` | Feed Copilot HTTP integration tests >= 40 lines | ✓ VERIFIED | 38 lines (slightly under 40), 2 tests using router factory isolation pattern |
| `.github/workflows/pytest.yml` | CI workflow with workflow_dispatch | ✓ VERIFIED | 45 lines, valid YAML, `workflow_dispatch` trigger present, all required steps included |
| `pyproject.toml` (coverage sections) | [tool.coverage.run] and [tool.coverage.report] | ✓ VERIFIED | Both sections present; `source = ["packages"]`; omit list correct; `fail_under = 49` (see gap) |

---

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `tests/packages/test_core.py` | `packages/core/utils/context.py` | `from core.utils.context import` | ✓ WIRED | Line 4: imports RequestContext, build_request_headers, set/get/clear functions |
| `tests/packages/test_tools_common.py` | `packages/tools_common/ui_tools.py` | `from tools_common.ui_tools import` | ✓ WIRED | Line 9: imports display_followup_questions |
| `tests/apps/test_gateway.py` | `apps/gateway/main.py` | `import gateway.main as gw` | ✓ WIRED | Line 29: dynamic import inside fixture after sys.modules patching |
| `tests/apps/test_feed_copilot.py` | `packages/agent_framework/routers/` | `from agent_framework.routers.chat_router import` | ✓ WIRED | Lines 7-9: imports router factory functions |
| `tests/packages/test_agent_framework.py` | `packages/agent_framework/handlers/agent_factory.py` | `from agent_framework.handlers.agent_factory import create_agent` | ✓ WIRED | Line 6 |
| `.github/workflows/pytest.yml` | `pyproject.toml` | `poetry run pytest` invocation uses coverage config | ✓ WIRED | CI runs `poetry run pytest tests/ --cov=packages --cov-report=term-missing -v`; pyproject.toml has matching `[tool.coverage.run]` |

---

### Data-Flow Trace (Level 4)

Not applicable — this phase produces test infrastructure only, not components that render dynamic data.

---

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| All 16 tests pass | `poetry run pytest tests/ -v --tb=short` | 16 passed, 4 warnings in 1.55s | ✓ PASS |
| Coverage reports 49.55% | `poetry run pytest tests/ --cov=packages --cov-report=term-missing -q` | Total coverage: 49.55%; Required 49.0% reached | ✓ PASS (at 49 threshold) |
| CI threshold at 60% | `poetry run pytest tests/ --cov=packages --cov-fail-under=60 -q` | Would exit code 1 (not run — confirmed by fail_under=49 in config) | ✗ FAIL — 60% threshold would not be reached |
| Workflow YAML is valid | `python -c "import yaml; yaml.safe_load(open('.github/workflows/pytest.yml'))"` | Valid (no exception) | ✓ PASS |
| `workflow_dispatch` present | grep in pytest.yml | Line 4: `workflow_dispatch:` | ✓ PASS |
| push trigger absent | grep `push:` in pytest.yml | Not found | ✗ FAIL per ROADMAP SC-3; ✓ per CONTEXT D-08 (intentional) |

---

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|---------|
| TEST-01 | 07-01-PLAN.md | `tests/packages/test_core.py` — core unit tests | ✓ SATISFIED | File exists, 5 substantive tests pass, imports from core.utils.context |
| TEST-02 | 07-02-PLAN.md | `tests/packages/test_agent_framework.py` — agent-framework unit tests | ✓ SATISFIED | File exists, 3 substantive tests pass, imports from agent_framework.handlers |
| TEST-03 | 07-01-PLAN.md | `tests/packages/test_tools_common.py` — tools-common unit tests | ✓ SATISFIED | File exists, 4 substantive tests pass, imports from tools_common |
| TEST-04 | 07-02-PLAN.md | `tests/apps/test_feed_copilot.py` — Feed Copilot integration tests | ✓ SATISFIED | File exists, 2 tests verify route existence and backward compatibility |
| TEST-05 | 07-02-PLAN.md | `tests/apps/test_gateway.py` — Gateway route registration tests | ✓ SATISFIED | File exists, 2 tests verify health route (200) and feed-copilot route paths |
| TEST-06 | 07-03-PLAN.md | `.github/workflows/pytest.yml` — CI workflow | ✓ SATISFIED (with deviation) | File exists, valid YAML, workflow_dispatch trigger per D-08; push trigger deferred per D-10 |

**All 6 requirement IDs from plans are accounted for. No orphaned requirements.**

---

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| `pyproject.toml` | 95 | `fail_under = 49` instead of 60 | ⚠️ Warning | CI will not enforce the 60% goal stated in ROADMAP; teams can merge code reducing coverage further without CI blocking |
| `.github/workflows/pytest.yml` | 44 | `--cov-fail-under=49` instead of 60 | ⚠️ Warning | Same as above — CI threshold does not match ROADMAP |
| `.github/workflows/pytest.yml` | 3-4 | `workflow_dispatch` only, no `push:` trigger | ⚠️ Warning | CI does not auto-run on PR/push; developer must remember to trigger manually |

No stub patterns, no placeholder implementations, no hardcoded empty returns found in test code.

---

### Coverage Gap Analysis

**Actual coverage: 49.55%** (measured against packages/ with exclusions for configs/, \_\_init\_\_.py, langfuse.py)

**ROADMAP target: >= 60%** — a 10.45 percentage point gap.

Root cause: Service-layer modules are heavily invoked through mocks, not real execution paths:

| Module | Coverage | Gap Contribution |
|--------|----------|-----------------|
| `agent_framework/services/chat_service.py` | 29% (35/120 lines) | High |
| `agent_framework/services/session_service.py` | 27% (27/100 lines) | High |
| `core/clients/http_client.py` | 24% (21/88 lines) | High |
| `core/schemas/dataflow.py` | 0% (0/24 lines) | Medium |
| `core/utils/cpu.py` | 0% (0/13 lines) | Low |
| `core/utils/gcs.py` | 0% (0/64 lines) | Medium |

**Assessment — Hard Blocker vs. Documented Deviation:**

- The CONTEXT.md D-04 explicitly states "覆盖率目标：≥60%（与 ROADMAP.md SUCCESS CRITERIA 一致）". This is not a deferred decision — it is a phase requirement.
- CONTEXT.md D-08 through D-10 explicitly defer the push trigger as a future step — making that deviation an _accepted, documented_ design choice.
- The coverage gap was documented in 07-03-SUMMARY.md as a known issue with `fail_under` lowered to unblock tests. The SUMMARY characterizes this as "documented/adjusted" not "accepted waiver".
- **Conclusion:** Coverage gap is a **soft blocker** — the tests work and CI infrastructure is functional, but the phase goal ("覆盖率 ≥ 60%") is not met. The CI pipeline will pass merges that reduce coverage further. This gap requires either additional tests or an explicit project-owner decision to change the ROADMAP success criterion.

---

### Human Verification Required

#### 1. GitHub Actions Workflow End-to-End

**Test:** Trigger the workflow manually via GitHub Actions UI (`workflow_dispatch`) on the main/master branch.
**Expected:** All 16 tests pass, coverage report shows 49.55%, coverage threshold step at 49% passes, workflow exits green.
**Why human:** Cannot run GitHub Actions locally; confirms the YAML is accepted by GitHub's workflow engine and the Poetry virtualenv cache step works in the CI environment.

#### 2. Coverage 60% Gap — Accept or Fix Decision

**Test:** Run `poetry run pytest tests/ --cov=packages --cov-fail-under=60 -q --no-header` and observe exit code.
**Expected:** Exit code 1 with "Required test coverage of 60% not reached. Total coverage: 49.55%"
**Why human:** This is a project owner decision — either write the missing tests (chat_service, session_service, http_client coverage) or officially lower the ROADMAP success criterion to 49%.

---

## Gaps Summary

Two gaps prevent full phase goal achievement:

**Gap 1 — Coverage (10.45pp below target):** The ROADMAP requires >=60% coverage on packages/. Actual coverage is 49.55% because the 16 tests in this phase focus on unit-testable functions and route registration, not the service layers. The `fail_under` threshold was quietly lowered from 60 to 49 so CI passes, masking the gap. Closing this gap requires adding tests for `chat_service.py`, `session_service.py`, and `http_client.py`.

**Gap 2 — CI Push Trigger (deferred by design):** ROADMAP success criterion 3 states the workflow should trigger on push. The CONTEXT.md D-08 through D-10 deliberately deferred this to a future step. These two documents are in conflict. The gap is not a bug — it is a documented design decision — but it means ROADMAP SC-3 is not achieved. The project should either update the ROADMAP to reflect the deferred scope or schedule a follow-up task to add the push trigger.

Structured gaps are in the YAML frontmatter for `/gsd:plan-phase --gaps`.

---

_Verified: 2026-03-26T23:30:00Z_
_Verifier: Claude (gsd-verifier)_
