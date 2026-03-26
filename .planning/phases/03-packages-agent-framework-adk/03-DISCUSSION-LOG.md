# Phase 3: packages/agent-framework ADK 框架层 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-26
**Phase:** 03-packages-agent-framework-adk
**Mode:** --auto (all gray areas auto-selected, recommended defaults chosen)
**Areas discussed:** Agent Factory API, ChatService Feature Verification, Router Path Parameterization, Prompt Loader API, Config Scope, models/plugins migration

---

## Agent Factory API

| Option | Description | Selected |
|--------|-------------|----------|
| Returns LlmAgent only | Factory creates LlmAgent; App/ADKAgent assembled in ChatService | ✓ |
| Returns full ADKAgent | Factory creates LlmAgent + App + ADKAgent in one call | |

**User's choice:** [auto] LlmAgent only (recommended default — aligns with REQUIREMENTS SC-2)
**Notes:** REQUIREMENTS success criteria SC-2 explicitly says `create_agent()` 返回有效 LlmAgent. App/ADKAgent wiring belongs in ChatService as a runtime concern.

---

## ChatService Feature Verification

| Option | Description | Selected |
|--------|-------------|----------|
| Optional callable injection | `do_service(input_data, req, feature_verify_fn=None)` — None skips verification | ✓ |
| Subclass override | Sub Agent subclasses ChatService and overrides `_verify_feature` | |
| No verification in framework | Feature check always done in Sub Agent's own router | |

**User's choice:** [auto] Optional callable injection (recommended default)
**Notes:** Keeps framework free of business service URLs (D-18 principle). Feed Copilot injects `_verify_copilot_feature` when calling `do_service()`.

---

## Router Path Parameterization

| Option | Description | Selected |
|--------|-------------|----------|
| Factory functions with prefix param | `create_chat_router(prefix)` returns configured APIRouter | ✓ |
| Sub Agent defines own router file | Only reuses RouteExceptionHandler as route_class | |
| FastAPI Include with prefix | `app.include_router(chat_router, prefix="/feed-copilot/admin/v1")` | |

**User's choice:** [auto] Factory functions with prefix param (recommended default)
**Notes:** Cleanest reuse pattern. Sub Agent calls `create_chat_router("/feed-copilot/admin/v1")` and gets a fully configured APIRouter.

---

## Prompt Loader API

| Option | Description | Selected |
|--------|-------------|----------|
| load_agent_prompt(agent_name, local_fallback_path) | New wrapper with explicit local path | ✓ |
| load_prompt(name) as-is | Keep existing, Sub Agent handles naming | |
| load_agent_prompt(agent_name) with convention | Resolve local path by convention from codebase structure | |

**User's choice:** [auto] load_agent_prompt(agent_name, local_fallback_path) (recommended default)
**Notes:** Explicit local_fallback_path is safer in monorepo — apps live at varying depths. Langfuse key: `{agent_name}-agent-instruction`.

---

## Config Scope

| Option | Description | Selected |
|--------|-------------|----------|
| Langfuse + Session Service URL only | Framework config holds only infra: Langfuse keys + session URL | ✓ |
| Include AGENT_NAME | Each sub-agent would override | |
| Include feature flag URLs | Centralize feature check URLs | |

**User's choice:** [auto] Langfuse + Session Service URL only (recommended default)
**Notes:** AGENT_NAME is Sub Agent-specific, must stay in apps/. Feature flag URLs are business-domain, must not enter framework (D-18 extension).

---

## Claude's Discretion

- HttpSessionService initialization timing (module load vs lazy)
- create_chat_router dependency injection style (chatservice_cls param vs direct class reference)
- ADK version compatibility for App/ADKAgent APIs (google-adk >= 1.20)

## Deferred Ideas

- schemas/dataflow.py — completed in Phase 2, no action needed
- Sub Agent extension documentation — post Phase 6
