---
phase: quick-260326-wcj
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - apps/feed_copilot/agent.py
  - apps/feed_copilot/router.py
  - apps/feed_copilot/configs/config.py
  - apps/feed_copilot/tools/  # DELETE entire directory
  - apps/feed_copilot/services/  # DELETE entire directory
  - apps/feed_copilot/routers/  # DELETE entire directory
  - tests/apps/test_feed_copilot.py
  - tests/apps/test_gateway.py
  - .planning/phases/06-apps-feed-copilot/06-CONTEXT.md
autonomous: true
must_haves:
  truths:
    - "feed_copilot only has chat/session/feedback routes, no product recommend endpoint"
    - "agent.py tools list contains only display_followup_questions and search_help_articles from tools_common"
    - "configs/config.py has no PRODUCT_LISTINGS_*, PRODUCTS_CENTER_*, FEED_SERVICE_* URLs"
    - "tools/, services/, routers/ directories do not exist under apps/feed_copilot/"
    - "All tests pass after cleanup"
  artifacts:
    - path: "apps/feed_copilot/agent.py"
      provides: "Chat-only agent with 2 general tools"
    - path: "apps/feed_copilot/router.py"
      provides: "Chat/session/feedback routes only"
    - path: "apps/feed_copilot/configs/config.py"
      provides: "AGENT_NAME + Dify RAG config only"
  key_links:
    - from: "apps/feed_copilot/router.py"
      to: "apps/feed_copilot/agent.py"
      via: "import adk_agent"
    - from: "apps/gateway/main.py"
      to: "apps/feed_copilot/router.py"
      via: "import router as feed_copilot_router"
---

<objective>
Strip apps/feed_copilot of all product-related business logic, retaining only chat functionality (chat, session, feedback routes). Delete product tools, recommend service/router, and product URL configs. Update tests and Phase 06 planning docs to reflect chat-only scope.

Purpose: feed_copilot should be a clean chat-only Sub Agent using shared packages (agent_framework, tools_common). Product business logic will be re-planned separately.
Output: Minimal feed_copilot with only chat capabilities; passing tests; updated planning docs.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@apps/feed_copilot/agent.py
@apps/feed_copilot/router.py
@apps/feed_copilot/configs/config.py
@apps/feed_copilot/tools/__init__.py
@apps/feed_copilot/routers/__init__.py
@apps/feed_copilot/routers/recommend_router.py
@apps/feed_copilot/services/recommend_service.py
@tests/apps/test_feed_copilot.py
@tests/apps/test_gateway.py
@.planning/phases/06-apps-feed-copilot/06-CONTEXT.md
</context>

<tasks>

<task type="auto">
  <name>Task 1: Delete product business logic and simplify feed_copilot to chat-only</name>
  <files>
    apps/feed_copilot/tools/ (DELETE entire directory)
    apps/feed_copilot/services/ (DELETE entire directory)
    apps/feed_copilot/routers/ (DELETE entire directory)
    apps/feed_copilot/agent.py
    apps/feed_copilot/router.py
    apps/feed_copilot/configs/config.py
  </files>
  <action>
    1. **Delete entire directories** (including __pycache__):
       - `rm -rf apps/feed_copilot/tools/`
       - `rm -rf apps/feed_copilot/services/`
       - `rm -rf apps/feed_copilot/routers/`

    2. **Rewrite `apps/feed_copilot/agent.py`** — remove ALL product tool imports from `feed_copilot.tools`. Keep ONLY:
       - `from tools_common.general_tools import detect_jailbreak`
       - `from tools_common.knowledge_tools import search_knowledge_base`
       - `from tools_common.ui_tools import display_followup_questions`
       - `search_help_articles = search_knowledge_base(...)` instantiation (Dify RAG)
       - `root_agent = create_agent(...)` with `tools=[display_followup_questions, search_help_articles]` only
       - `adk_agent = create_adk_agent(root_agent, AGENT_NAME)`
       - `dynamic_instructions()` function stays as-is
       - `before_model_callback=[detect_jailbreak]` stays
       - All other imports (ag_ui_adk, agent_framework, core, feed_copilot.configs) stay

    3. **Rewrite `apps/feed_copilot/router.py`** — remove recommend_router import and include:
       ```python
       """Feed Copilot router aggregation -- single router for Gateway registration."""
       from fastapi import APIRouter

       from agent_framework.routers.chat_router import create_chat_router
       from agent_framework.routers.feedback_router import create_feedback_router
       from agent_framework.routers.session_router import create_session_router
       from feed_copilot.agent import adk_agent
       from feed_copilot.configs.config import AGENT_NAME

       _PREFIX = "/feed-copilot/admin/v1"

       router = APIRouter()
       router.include_router(create_chat_router(prefix=_PREFIX, agent=adk_agent))
       router.include_router(create_session_router(prefix=_PREFIX, app_name=AGENT_NAME))
       router.include_router(create_feedback_router(prefix=_PREFIX))
       ```

    4. **Rewrite `apps/feed_copilot/configs/config.py`** — remove ALL business URL constants. Keep ONLY:
       - `AGENT_NAME = "feed_copilot_agent"`
       - Dify RAG config: `DIFY_BASE_URL`, `DIFY_WORKFLOW_URL`, `DIFY_RAG_WORKFLOW_KEY`
       - Required imports for above (`os`, `core.configs.config.DIFF_ENV_CONFIG`, `core.configs.config_center.config_center_conf`, `core.constants.constant.CC_DIFY_RAG_WORKFLOW_KEY`, `core.constants.constant.ENV_DIFY_RAG_WORKFLOW_KEY`)
       - DELETE: `MAX_CONCURRENT_WORKERS`, all `PRODUCT_LISTINGS_*` URLs (7 constants), all `PRODUCTS_CENTER_*` URLs (4 constants), all `FEED_SERVICE_*` URLs (4 constants)
  </action>
  <verify>
    <automated>cd /Users/gc.li/Documents/data.automizelyapi.com_one-agent && test ! -d apps/feed_copilot/tools && test ! -d apps/feed_copilot/services && test ! -d apps/feed_copilot/routers && python -c "import ast; ast.parse(open('apps/feed_copilot/agent.py').read()); ast.parse(open('apps/feed_copilot/router.py').read()); ast.parse(open('apps/feed_copilot/configs/config.py').read()); print('All files parse OK')" && ! grep -q "product_listing\|products_center\|feed_service\|recommend" apps/feed_copilot/agent.py apps/feed_copilot/router.py apps/feed_copilot/configs/config.py && echo "No product references remain"</automated>
  </verify>
  <done>
    - tools/, services/, routers/ directories completely removed from apps/feed_copilot/
    - agent.py has only 2 tools: display_followup_questions, search_help_articles
    - router.py has only 3 routes: chat, session, feedback (no recommend)
    - config.py has only AGENT_NAME + Dify RAG config (no product/feed service URLs)
    - All modified Python files parse without syntax errors
    - No references to product_listing, products_center, feed_service, recommend in modified files
  </done>
</task>

<task type="auto">
  <name>Task 2: Update tests and fix gateway mocks to match chat-only feed_copilot</name>
  <files>
    tests/apps/test_feed_copilot.py
    tests/apps/test_gateway.py
  </files>
  <action>
    1. **Update `tests/apps/test_feed_copilot.py`** — no changes needed; it already only tests chat/session/feedback routes using framework router factories directly (does not import from feed_copilot.tools or routers).

    2. **Update `tests/apps/test_gateway.py`** — remove mocks for deleted modules:
       - REMOVE lines mocking `feed_copilot.routers.recommend_router` and `feed_copilot.routers` (lines 18-21) since those modules no longer exist
       - REMOVE the `feed_copilot.routers.recommend_router` and `feed_copilot.routers` from sys.modules.setdefault calls
       - KEEP the `feed_copilot.agent` mock (still needed to prevent ADK/Langfuse init in tests)
       - KEEP the `feed_copilot.router` cache clearing (line 26)
       - The `test_gateway_has_feed_copilot_routes` test stays — it checks chat/session/feedback routes which still exist
       - REMOVE any assertion for recommend-attributes route if present (currently not asserted)

    3. Run full test suite to confirm all tests pass.
  </action>
  <verify>
    <automated>cd /Users/gc.li/Documents/data.automizelyapi.com_one-agent && python -m pytest tests/ -x -q 2>&1 | tail -5</automated>
  </verify>
  <done>
    - test_gateway.py no longer mocks deleted recommend_router module
    - test_feed_copilot.py still passes (chat/session/feedback route checks)
    - Full test suite passes with 0 failures
  </done>
</task>

<task type="auto">
  <name>Task 3: Update Phase 06 planning docs to reflect chat-only scope</name>
  <files>
    .planning/phases/06-apps-feed-copilot/06-CONTEXT.md
  </files>
  <action>
    Update `.planning/phases/06-apps-feed-copilot/06-CONTEXT.md`:

    1. In `<domain>` section, update the scope description:
       - Change scope to: "FC-01 ~ FC-02, FC-13 ~ FC-15: agent.py (chat-only, 2 general tools), router.py (chat/session/feedback), configs/ (AGENT_NAME + Dify RAG), prompts/agent_instruction.md, pyproject.toml, gateway registration"
       - Add to "not in this phase": "Product business logic tools (FC-03~FC-12, FC-16 tool exports) -- removed; to be re-planned as separate feature"

    2. In `<decisions>` section:
       - Mark D-08, D-09, D-10 (recommend endpoint) as **REMOVED** -- product recommend endpoint deleted
       - Mark D-11 business URL configs (PRODUCT_LISTINGS_*, PRODUCTS_CENTER_*, FEED_SERVICE_*, MAX_CONCURRENT_WORKERS) as **REMOVED** -- keep only AGENT_NAME + Dify RAG
       - Mark D-16, D-17, D-18 tool migration decisions as **REMOVED** -- all product tools deleted
       - Keep D-01 through D-07 (agent.py structure, router aggregation, gateway registration) as they still apply
       - Keep D-13, D-14, D-15 (config infra, prompt loading) as they still apply

    3. In `<canonical_refs>` section:
       - Remove references to old tool files, recommend_service, recommend_router migration sources
       - Keep references to agent_framework factories and core config

    4. In `<code_context>` section:
       - Remove tool migration patterns and recommend endpoint integration points
       - Keep agent assembly and router aggregation patterns

    5. In `<specifics>` section:
       - Remove recommend_service.py newrelic mention
       - Remove search_help_articles tools/__init__.py instantiation note (now done directly in agent.py)
  </action>
  <verify>
    <automated>cd /Users/gc.li/Documents/data.automizelyapi.com_one-agent && grep -c "REMOVED" .planning/phases/06-apps-feed-copilot/06-CONTEXT.md && ! grep -q "product_listing_tools\|product_listing_update_tools\|products_center_tools" .planning/phases/06-apps-feed-copilot/06-CONTEXT.md || echo "Old tool references cleaned"</automated>
  </verify>
  <done>
    - 06-CONTEXT.md reflects chat-only scope
    - Product-related decisions marked as REMOVED
    - Canonical refs and code context updated to remove tool migration references
  </done>
</task>

</tasks>

<verification>
1. `test ! -d apps/feed_copilot/tools && test ! -d apps/feed_copilot/services && test ! -d apps/feed_copilot/routers` -- product directories gone
2. `grep -r "product_listing\|products_center\|feed_service\|recommend" apps/feed_copilot/ --include="*.py"` -- returns nothing
3. `python -m pytest tests/ -x -q` -- all tests pass
4. Gateway still registers chat/session/feedback routes (covered by test_gateway.py)
</verification>

<success_criteria>
- apps/feed_copilot/ contains ONLY: __init__.py, agent.py, router.py, configs/, prompts/, pyproject.toml
- agent.py tools list has exactly 2 tools (display_followup_questions, search_help_articles)
- router.py has exactly 3 sub-routers (chat, session, feedback)
- config.py has exactly 4 constants (AGENT_NAME, DIFY_BASE_URL, DIFY_WORKFLOW_URL, DIFY_RAG_WORKFLOW_KEY)
- All 16+ existing tests pass
- Phase 06 planning docs updated to match actual chat-only scope
</success_criteria>

<output>
After completion, create `.planning/quick/260326-wcj-apps-feed-copilot-product-planning-phase/260326-wcj-SUMMARY.md`
</output>
