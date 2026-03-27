# Retrospective: One Agent

## Milestone: v1.0 — One Agent MVP

**Shipped:** 2026-03-27
**Phases:** 8 | **Plans:** 24 | **Tasks:** 34
**Timeline:** 2 days (2026-03-26 → 2026-03-27)

### What Was Built

- Poetry Workspace monorepo — 5 members: core, agent-framework, tools-common, gateway, feed-copilot
- packages/core: HTTP clients, constants, exceptions, schemas, utils, config (infra-only)
- packages/agent-framework: ADK factory + Chat/Session/Feedback services + router factories
- packages/tools-common: Jailbreak detection + RAG knowledge base abstraction
- apps/gateway: thin FastAPI entry point with middleware and health check
- apps/feed-copilot: Feed Copilot Sub Agent migrated from monolith, chat SSE via AG-UI
- pytest suite (16 tests) + GitHub Actions CI
- apps/returns-agent: BaseAgent inheritance pattern validated, gateway registration complete

### What Worked

- **YOLO mode + complete design doc**: Having the full technical design document (`docs/技术设计文档/One Agent 技术设计方案-GSD.md`) before starting let execution proceed without research phases. Near-zero rework on architecture decisions.
- **Layered execution order**: Phases followed dependency order strictly (packages before apps). Zero dependency-related blockers across 8 phases.
- **BaseAgent quick task**: Inserting the BaseAgent quick task (260327-fir) before Phase 8 meant Phase 8 could simply inherit from a validated base — no back-and-forth on the inheritance API.
- **Graceful degradation pattern**: `try/except` lazy imports for config_center, Langfuse, and GCP init — consistent across all packages. No failures in local dev without network.
- **Single ruff toolchain**: Replacing isort+black+flake8 with ruff eliminated pre-commit conflicts. Zero lint-related plan blockers.

### What Was Inefficient

- **REQUIREMENTS.md traceability table stuck at "Pending"**: The table was never updated during execution. Phase summaries correctly documented delivery, but REQUIREMENTS.md checkboxes for TEST-01~05 remained unchecked despite Phase 7 delivering them. Pure documentation debt.
- **Phase 6 plan numbering gap**: Plans went 01, 04 (skipped 02-03 from quick task deletion). Caused roadmap analyze to show 5/2 plan discrepancy. Not blocking but confusing.
- **apps/sub-agent-3/returns_agent two-layer nesting**: Initial Phase 8 created an extra directory layer that had to be flattened afterward. Should have followed feed_copilot pattern from the start.
- **MILESTONES.md raw extraction**: gsd-tools milestone complete extracted raw SUMMARY.md content including "One-liner:" labels as bullet points. Required manual cleanup.

### Patterns Established

- **Sub Agent template**: inherit `BaseAgent`, override `get_instruction()` + `dynamic_instructions()` + `tools` property, register in `apps/gateway/main.py`
- **App directory layout**: `apps/<name>/` IS the Python package; `pyproject.toml` inside with `packages = [{include = "<name>", from = ".."}]`
- **Service layer mocking**: inject sys.modules before gateway.main import to prevent Langfuse/ADK init in tests
- **Config pattern**: infra vars in `core.configs.config`, business URLs in `<app>.configs.config`, Dify/Langfuse env vars in `core.constants.constant`

### Key Lessons

1. Match the directory pattern of existing apps from the start — don't create extra nesting layers to "organize"
2. Update REQUIREMENTS.md traceability table in-phase, not at milestone close — it becomes stale immediately
3. Quick tasks before a phase (BaseAgent) pay dividends — Phase 8 was a single straightforward plan
4. The design doc's module classification (MIGRATE_AS_IS / MIGRATE_ADAPT / MIGRATE_REFACTOR) was highly accurate — follow it strictly, don't second-guess

### Cost Observations

- Model mix: balanced profile throughout (sonnet-4.x default)
- Sessions: 2 days, ~10+ context windows
- Notable: Phase 6 was largest (40+ tool files) — splitting into foundation + assembly plans (01, 04) was the right call

---

## Cross-Milestone Trends

| Milestone | Phases | Plans | Days | Key Pattern |
|-----------|--------|-------|------|-------------|
| v1.0 MVP  | 8      | 24    | 2    | Design doc → skip research → YOLO execution |
