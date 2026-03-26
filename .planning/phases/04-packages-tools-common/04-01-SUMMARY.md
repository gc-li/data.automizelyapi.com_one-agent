---
phase: 04-packages-tools-common
plan: 01
subsystem: packages/tools_common
tags: [jailbreak-detection, adk-callback, ui-tools, google-adk]
dependency_graph:
  requires: [packages/core/clients/llm_gateway_client.py, packages/core/constants/constant.py]
  provides: [tools_common.general_tools, tools_common.ui_tools]
  affects: [apps/feed-copilot, any future sub-agent using jailbreak detection or followup UI]
tech_stack:
  added: [google-adk >=1.0.0]
  patterns: [ADK before_model_callback, factory function pattern for parameterized callbacks]
key_files:
  created:
    - packages/tools_common/general_tools.py
    - packages/tools_common/ui_tools.py
  modified:
    - packages/tools_common/pyproject.toml
decisions:
  - "detect_jailbreak delegates to _detect_jailbreak_impl to avoid code duplication with create_jailbreak_detector"
  - "Generic rejection message uses 'your assistant' as default agent_name per D-03 (no branding)"
  - "ui_tools.py has no core dependency per D-11 — only google-adk and stdlib"
metrics:
  duration: "139s"
  completed: "2026-03-26T10:20:06Z"
  tasks_completed: 2
  files_created: 2
  files_modified: 1
---

# Phase 04 Plan 01: tools-common — Jailbreak Detection and UI Tools Summary

**One-liner:** ADK jailbreak detection callback + factory and followup question UI tool, migrated from Feed Copilot with LLMGatewayClient and generic branding.

## What Was Built

- `packages/tools_common/general_tools.py`: Jailbreak detection as ADK `before_model_callback` using `LLMGatewayClient.get_chat_completions` with GPT-4.1 at temperature=0. Exposes `detect_jailbreak` (fixed default agent name "your assistant") and `create_jailbreak_detector(agent_name)` factory for custom rejection messages. Private `_detect_jailbreak_impl` avoids duplication.
- `packages/tools_common/ui_tools.py`: `display_followup_questions` migrated as-is from old Feed Copilot — renders 2-3 clickable suggestion buttons via ADK ToolContext, sets `skip_summarization=True`, no core dependency.
- `packages/tools_common/pyproject.toml`: Added `google-adk = ">=1.0.0"` dependency.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Update pyproject.toml and create general_tools.py | 98d0f7c | pyproject.toml, general_tools.py |
| 2 | Create ui_tools.py | 19cf478 | ui_tools.py |

## Decisions Made

1. `_detect_jailbreak_impl` private function holds all jailbreak detection logic; `detect_jailbreak` and `create_jailbreak_detector` both delegate to it — avoids code duplication while supporting parameterized agent name.
2. Default rejection message uses `"your assistant"` per D-03 — no Feed Copilot or AfterShip branding.
3. `ui_tools.py` has zero core imports per D-11 — only `json` stdlib and `google.adk.tools.tool_context.ToolContext`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Removed Feed Copilot branding from docstring example**
- **Found during:** Post-task verification
- **Issue:** `create_jailbreak_detector` docstring had `e.g., "Feed Copilot"` as example agent_name, which triggered the `grep -r "Feed Copilot"` acceptance check
- **Fix:** Changed docstring example to `e.g., "the product assistant"`
- **Files modified:** packages/tools_common/general_tools.py
- **Commit:** 8f95786

## Self-Check: PASSED

- [x] packages/tools_common/general_tools.py exists
- [x] packages/tools_common/ui_tools.py exists
- [x] packages/tools_common/pyproject.toml contains google-adk
- [x] Commits 98d0f7c, 19cf478, 8f95786 present in git log
- [x] Imports verified: `from tools_common.general_tools import detect_jailbreak, create_jailbreak_detector` exits 0
- [x] Imports verified: `from tools_common.ui_tools import display_followup_questions` exits 0
- [x] No AigcClient, Feed Copilot, AfterShip in .py files
- [x] No apps/ imports
- [x] No one-agent-agent-framework dep in pyproject.toml
