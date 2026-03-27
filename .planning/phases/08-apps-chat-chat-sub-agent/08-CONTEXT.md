# Phase 8 Context: apps/chat Chat Sub Agent

## Phase Goal
Create the `apps/chat` Sub Agent — directory structure, `ChatAgent` inheriting `BaseAgent`, Gateway route registration, SSE streaming available at `POST /chat/admin/v1/chat`.

---

## Locked Decisions

### Architecture
- Mirror `apps/feed_copilot` exactly: `agent.py`, `router.py`, `configs/config.py`, `tools/` (empty `__init__.py`), `routers/` (not used directly — router assembled in `router.py`)
- `ChatAgent` inherits `BaseAgent` from `agent_framework.agents.base_agent`
- `before_model_callback = detect_jailbreak` (same pattern as FeedCopilotAgent — Phase 6)
- `tools = [display_followup_questions]` only — CHAT-03 scope, no RAG/Dify in this phase
- No `dynamic_instructions` — static `get_instruction()` is sufficient for a generic agent

### Prompt / Instruction
- **Hardcoded string** — no Langfuse, no `configs/prompt.py`, no `prompts/` directory
- `get_instruction()` returns a literal:
  ```
  "You are a helpful assistant. Answer user questions clearly."
  ```

### Config
- `configs/config.py` contains only `AGENT_NAME = "chat_agent"` — used for Langfuse tracing metadata
- No Dify URLs or knowledge-base config (no RAG in this phase)

### Gateway Registration
- Route prefix: `/chat/admin/v1/` (CHAT-04)
- Gateway `main.py` adds one `app.include_router(chat_router)` call, same as feed_copilot
- Router object exported from `apps/chat/router.py` as `router`

### Package Setup
- `pyproject.toml`: `name = "one-agent-chat"`, `packages = [{include = "chat", from = ".."}]`
- Dependencies: `one-agent-framework` (path), `one-agent-tools-common` (path)

---

## Deferred (out of scope for Phase 8)
- Knowledge base / RAG via Dify — no Dify workflow key exists for Chat yet
- `dynamic_instructions` / user resource context injection — Chat is generic for now
- Langfuse prompt management for Chat Agent — not needed with hardcoded instruction
