# Milestones

## v1.0 One Agent MVP (Shipped: 2026-03-27)

**Phases completed:** 8 phases, 24 plans, 34 tasks
**Timeline:** 2026-03-26 → 2026-03-27 (2 days)
**Codebase:** 81 Python source files, ~4,300 LOC

**Key accomplishments:**

- Python Monorepo with Poetry Workspace — 5 workspace members (core, agent-framework, tools-common, gateway, feed-copilot) fully installed via single `poetry install`
- `packages/core` shared infrastructure — HTTP clients, constants, exceptions, schemas, utils, config — zero business logic
- `packages/agent-framework` ADK framework layer — Agent Factory, generalized Chat/Session/Feedback services, parameterized router factories
- `packages/tools-common` reusable tools — Jailbreak detection (ADK before_model_callback), Followup UI, RAG knowledge base abstraction
- `apps/gateway` thin HTTP entry point — CORS + request logging middleware, `/v1/whoami` health check, Gunicorn config
- `apps/feed-copilot` Sub Agent migrated from monolith — Chat SSE stream via AG-UI protocol at `/feed-copilot/admin/v1/*`
- pytest test suite + GitHub Actions CI — 16 unit/integration tests, 49% package coverage
- `BaseAgent` inheritance pattern — ReturnsAgent foundation in `apps/returns-agent/` validates the Sub Agent template

**Architecture validated:**
- Single-direction dependency: apps → packages (never reverse)
- Sub Agent isolation: no cross-app imports
- packages stateless: all business config stays in apps

---
