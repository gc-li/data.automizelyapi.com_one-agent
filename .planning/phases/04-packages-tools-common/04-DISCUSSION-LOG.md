# Phase 4: packages/tools-common 通用工具 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Mode:** Auto (`--auto`)
**Date:** 2026-03-26

---

## Gray Areas Auto-Selected

All 4 gray areas auto-selected in `--auto` mode.

---

## Area 1: Jailbreak Detector API

**Question:** How to pass `agent_name` to ADK callback with fixed signature `(CallbackContext, LlmRequest) -> Optional[LlmResponse]`?

**Options considered:**
| Option | Notes |
|--------|-------|
| Generic hardcoded message (no customization) | Simple, but loses brand personalization for Sub Agents |
| Factory function `create_jailbreak_detector(agent_name)` | Enables customization via closure; ADK signature preserved |
| `agent_name` as environment variable | Global state, violates packages stateless principle |

**[auto] Selected:** Factory function `create_jailbreak_detector(agent_name: str) -> Callable` (recommended default)

**Rationale:** ADK `before_model_callback` has a fixed signature — configuration must come from outside. Factory pattern creates a closure that captures `agent_name`, returning a properly-signatured callback. Also export `detect_jailbreak` directly with generic message for simple use cases.

---

## Area 2: LLM Client for Jailbreak Detection

**Question:** Which LLM client should `detect_jailbreak` use?

**Options considered:**
| Option | Notes |
|--------|-------|
| `LLMGatewayClient` from `core.clients` | Consistent with Phase 2 renaming; already configured |
| Injectable client parameter | Factory could accept client — adds flexibility but complexity |
| Keep `AigcClient` | Not available in new packages; violates migration plan |

**[auto] Selected:** `LLMGatewayClient` from `core.clients.llm_gateway_client` with `MODEL_GPT_4_1` (recommended default)

**Rationale:** Direct replacement decided in Phase 2 (D-05/D-06). LLMGatewayClient is already configured with LLM_GATEWAY_BASE_URL and LLM_GATEWAY_API_KEY from core config.

---

## Area 3: RAG Config Injection

**Question:** How to pass Sub Agent-specific Dify config (`workflow_url`, `workflow_key`, `am_api_key`) without polluting ADK Tool schema?

**Options considered:**
| Option | Notes |
|--------|-------|
| Function parameters in tool signature | Config appears in ADK schema — model would try to fill them |
| `KnowledgeConfig` dataclass at call time | Same problem — extra params pollute ADK schema |
| Factory function returning `(query: str) -> str` closure | Config baked into closure; ADK sees clean single-param tool |
| Environment variable reading | Global state; can't have multiple RAG backends per process |

**[auto] Selected:** Factory pattern — `search_knowledge_base(url, key, am_api_key) -> Callable[[str], str]` (recommended default)

**Rationale:** ADK parses the returned callable's signature for tool schema. The closure captures config, exposing only `(query: str) -> str` to ADK. Rename from `search_help_articles` to `search_knowledge_base` per REQUIREMENTS SC-3.

---

## Area 4: File Split

**Question:** How to split old `general_tools.py` (contains both Jailbreak and Followup UI)?

**Options considered:**
| Option | Notes |
|--------|-------|
| Keep in single file | Violates REQUIREMENTS TOOL-01/TOOL-02 and import paths |
| Split: `general_tools.py` + `ui_tools.py` | Matches REQUIREMENTS exactly |

**[auto] Selected:** Split as defined in REQUIREMENTS (requirements-locked)

**Rationale:** REQUIREMENTS explicitly defines TOOL-01 as `general_tools.py` and TOOL-02 as `ui_tools.py`. Success criteria also specifies `from tools_common.ui_tools import display_followup_questions`.

---

## Summary

4 gray areas resolved automatically. No deferred ideas, no scope creep detected. Phase scope is clear and well-defined by prior requirements analysis.
