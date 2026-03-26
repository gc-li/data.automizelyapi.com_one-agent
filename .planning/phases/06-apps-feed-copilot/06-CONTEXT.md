# Phase 6: apps/feed-copilot Feed Copilot Sub Agent - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

将旧代码库 Feed Copilot 业务逻辑迁移为符合新架构的第一个 Sub Agent（`apps/feed-copilot/`），使用 Phase 3 的 `create_agent()` 工厂和 Phase 3 的 router factories 组装。在 Gateway 注册路由，API 路径向后兼容（`/feed-copilot/admin/v1/*`）。

**范围：** FC-01 ~ FC-16：agent.py、router.py、tools/（8个工具文件）、services/recommend_service.py、routers/recommend_router.py、configs/（config.py、prompt.py）、prompts/agent_instruction.md、pyproject.toml，以及修改 apps/gateway/main.py 注册路由。

**不在此阶段：**
- Main Agent 意图识别/A2A 路由 — Out of Scope（PROJECT.md 明确）
- Tracking / Returns / Shipping Sub Agents — 占位符已存在，业务逻辑后续规划
- 修改 packages/ 任何内容 — packages 已完整，此阶段仅 apps/

</domain>

<decisions>
## Implementation Decisions

### agent.py 结构（FC-01）

- **D-01:** `apps/feed-copilot/agent.py` 是模块级组装文件，声明两个模块级变量：
  - `root_agent: LlmAgent` — 通过 `create_agent()` 工厂创建，供 `adk web` debug 入口发现
  - `adk_agent: ADKAgent` — 通过 `ChatService.create_adk_agent(root_agent, AGENT_NAME)` 创建，供 `router.py` 导入
- **D-02:** `dynamic_instructions(ctx: ReadonlyContext) -> str` 函数：从 `CONTEXT_STATE_KEY` 读取 context items → `parse_user_resource_from_context_items` → `build_user_resource_prompt` → 拼接到 `AGENT_INSTRUCTION`，与旧 `chat_handler.py` 逻辑 MIGRATE_AS_IS（仅更新导入路径）
- **D-03:** `before_model_callback=[detect_jailbreak]`（从 `tools_common.general_tools` 导入），保持 Phase 4 决策
- **D-04:** `AGENT_NAME = "feed_copilot_agent"` 定义在 `apps/feed-copilot/configs/config.py` 中，`agent.py` 从那里导入

[auto] agent.py — Q: "How to structure agent.py?" → Selected: "module-level root_agent + adk_agent, dynamic_instructions MIGRATE_AS_IS" (mirrors old chat_handler pattern with new factory calls)

### router.py 聚合模式（FC-02）

- **D-05:** `apps/feed-copilot/router.py` 导入 `adk_agent`（来自 `agent.py`），调用三个 router factories 创建子路由，再创建一个父 `APIRouter` 通过 `include_router()` 聚合所有路由，最终暴露单个 `router` 对象
- **D-06:** 路由结构：
  - `create_chat_router(prefix="/feed-copilot/admin/v1", agent=adk_agent)` → chat endpoint
  - `create_session_router(prefix="/feed-copilot/admin/v1")` → session endpoints
  - `create_feedback_router(prefix="/feed-copilot/admin/v1")` → feedback endpoint
  - `recommend_router`（来自 `routers/recommend_router.py`）→ recommend endpoint
- **D-07:** Gateway 注册：`apps/gateway/main.py` 中添加 `from feed_copilot.router import router as feed_copilot_router; app.include_router(feed_copilot_router)`，替换 Phase 5 占位符注释

[auto] Router aggregation — Q: "How to combine sub-routers?" → Selected: "single APIRouter with include_router calls, exported as router" (consistent with Phase 5 D-13 expectation: `from feed_copilot.router import router`)

### recommend endpoint（FC-12 扩展）

- **D-08:** 新增 `apps/feed-copilot/routers/recommend_router.py`：MIGRATE_ADAPT 自旧 `recommend_router.py`，仅更新导入路径到 `core.*`
- **D-09:** 新增 `apps/feed-copilot/services/recommend_service.py`：MIGRATE_ADAPT，更新导入路径（`constants` → `core.constants`，`exceptions` → `core.exceptions`，`schemas` → `core.schemas`，`utils.context` → `core.utils.context`），用 `resp.model_dump()` 替换 `fastapi.encoders.jsonable_encoder`（D-13 模式，Phase 2/3 已确立）
- **D-10:** `POST /feed-copilot/admin/v1/recommend-attributes` 路径保持不变（向后兼容）

[auto] Recommend endpoint — Q: "Separate router file or inline?" → Selected: "separate routers/recommend_router.py + services/recommend_service.py" (keeps router.py clean, consistent with project flat layout pattern)

### Feed Copilot 配置（FC-13）

- **D-11:** `apps/feed-copilot/configs/config.py` 持有所有业务 URL 配置（从旧 `configs/config.py` MIGRATE_ADAPT，移除已迁移到 packages 的内容）：
  - `AGENT_NAME = "feed_copilot_agent"`
  - `MAX_CONCURRENT_WORKERS = 5`（`product_listing_update_tools` 使用）
  - PRODUCT_LISTINGS 相关 URL（7个）
  - PRODUCTS_CENTER 相关 URL（4个）
  - FEED_SERVICE 相关 URL（4个）
  - DIFY 相关配置（`DIFY_BASE_URL`、`DIFY_WORKFLOW_URL`、`DIFY_RAG_WORKFLOW_KEY`）
- **D-12:** 以下配置**不**在 feed-copilot config 中（已迁移到 packages）：
  - LANGFUSE_* → `agent_framework.configs.config`
  - SESSION_SERVICE_URL → `agent_framework.configs.config`
  - LLM_GATEWAY_BASE_URL / AIGC_* → `core.configs.config`（已重命名）
  - GCS_* → `core.configs.config`
- **D-13:** `DIFF_ENV_CONFIG` 从 `core.configs.config` 导入（不重复读 YAML）

[auto] Config scope — Q: "What belongs in feed-copilot config?" → Selected: "business URLs (product_listings, products_center, feed_service, dify) + AGENT_NAME + MAX_CONCURRENT_WORKERS" (strict separation per D-18 from Phase 2 decisions)

### Prompt 加载（FC-14, FC-15）

- **D-14:** `apps/feed-copilot/configs/prompt.py` 单行：`AGENT_INSTRUCTION = load_agent_prompt("feed_copilot_agent")`，从 `agent_framework.configs.prompt_loader` 导入 `load_agent_prompt`
- **D-15:** `apps/feed-copilot/prompts/agent_instruction.md` 存在作为本地 fallback（当 Langfuse 不可用时），内容可为占位符注释（"# Feed Copilot Agent Instruction\n# TODO: Add instruction"）

[auto] Prompt loading — Q: "How to load agent prompt?" → Selected: "thin wrapper AGENT_INSTRUCTION = load_agent_prompt('feed_copilot_agent')" (exact same pattern as old prompt.py, just using generalized loader from Phase 3)

### 工具迁移策略（FC-03 ~ FC-11）

- **D-16:** 所有工具文件（`product_listing_tools.py`、`product_listing_update_tools.py`、`product_listing_task_tools.py`、`product_listing_recommend_tools.py`、`products_center_tools.py`、`products_center_update_tools.py`、`feed_events_tools.py`、`plan_tools.py`、`base_query.py`、`helpers.py`）均为 **MIGRATE_AS_IS**：仅更新导入路径前缀（`constants.` → `core.constants.`，`exceptions.` → `core.exceptions.`，`configs.config.` → `feed_copilot.configs.config.`，`utils.` → `core.utils.`，`clients.` → `core.clients.`）
- **D-17:** `tools/__init__.py` 保留聚合导出模式（与旧代码相同），供 `agent.py` 做批量导入
- **D-18:** `display_followup_questions` 和 `search_help_articles` **从 `tools_common` 导入**（Phase 4 已迁移），不再在 `tools/` 中定义。`tools/__init__.py` 不重新导出这两个工具（它们由 `agent.py` 直接从 `tools_common` 导入）
- **D-19:** `detect_jailbreak` 同样从 `tools_common.general_tools` 导入，不在 `tools/` 中

[auto] Tool migration — Q: "MIGRATE_AS_IS or adapt?" → Selected: "MIGRATE_AS_IS for all tool files — only import path prefix updates needed, no logic changes" (established pattern from Phases 2-5)

### pyproject.toml（FC-16）

- **D-20:** `apps/feed-copilot/pyproject.toml` 依赖：`one-agent-framework`（path dep）、`one-agent-tools-common`（path dep）。不直接依赖 `core`（通过 framework 传递）

### Claude's Discretion

- `apps/feed-copilot/__init__.py` 内容 — 空文件即可
- `apps/feed-copilot/routers/__init__.py` 是否导出 recommend_router — Claude 决定（推荐：导出供 router.py 导入）
- `apps/feed-copilot/services/__init__.py` 是否导出 RecommendService — Claude 决定（推荐：空文件，router 直接导入 service）
- `prompts/agent_instruction.md` 占位符内容 — Claude 决定
- 工具 import 语句排序（ruff 会自动修正）

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 旧代码库（迁移源）— 所有工具文件

- `docs/data.automizelyapi.com_feed-copilot-python-master/app/handlers/chat_handler.py` — `root_agent` 组装逻辑（含 dynamic_instructions、全部工具列表、before_model_callback）— agent.py 的迁移源
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/config.py` — 旧业务配置（FC-13 迁移源，选取业务 URL 部分）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/prompt.py` — 旧 prompt 加载模式
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/tools/__init__.py` — 工具聚合导出模式
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/tools/` — 所有 10 个工具文件（FC-03~FC-11 迁移源）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/services/recommend_service.py` — FC-12 迁移源
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/routers/recommend_router.py` — recommend router 迁移源

### 当前项目（新架构接口）

- `packages/agent_framework/handlers/agent_factory.py` — `create_agent()` 工厂签名（D-01 使用）
- `packages/agent_framework/services/chat_service.py` — `create_adk_agent()` 签名（D-01 使用）
- `packages/agent_framework/routers/chat_router.py` — `create_chat_router(prefix, agent, feature_verify_fn)` 签名
- `packages/agent_framework/routers/session_router.py` — `create_session_router(prefix)` 签名
- `packages/agent_framework/routers/feedback_router.py` — `create_feedback_router(prefix)` 签名
- `packages/agent_framework/configs/prompt_loader.py` — `load_agent_prompt(agent_name)` 签名（D-14 使用）
- `packages/tools_common/general_tools.py` — `detect_jailbreak` callback（D-03 使用）
- `packages/tools_common/ui_tools.py` — `display_followup_questions` tool（D-18 使用）
- `packages/tools_common/knowledge_tools.py` — `search_help_articles` factory（D-18 使用）
- `packages/core/configs/config.py` — `DIFF_ENV_CONFIG`（D-13 — feed-copilot config 从这里导入）
- `apps/gateway/main.py` — Phase 5 占位符注释位置（D-07：在此添加 feed_copilot router 注册）

### 需求文档

- `.planning/REQUIREMENTS.md` §FC-01 ~ FC-16 — Feed Copilot Sub Agent 验收标准
- `.planning/REQUIREMENTS.md` §GW-01 — Gateway router 注册验收标准（Phase 6 修改 main.py）

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets（新架构 packages）

- `agent_framework.handlers.agent_factory.create_agent()` — 接受 name, model, tools, instruction_fn, before_model_callback, plugins
- `agent_framework.services.chat_service.create_adk_agent(root_agent, app_name)` — 返回 ADKAgent，已内置 HttpSessionService singleton 和 LlmCostHeadersPlugin
- `agent_framework.routers.{chat,session,feedback}_router` — 三个 factory functions，均接受 `prefix` 参数
- `agent_framework.configs.prompt_loader.load_agent_prompt` — 按 agent_name 加载 Langfuse prompt，本地 fallback
- `tools_common.general_tools.detect_jailbreak` — ADK before_model_callback，直接用
- `tools_common.ui_tools.display_followup_questions` — ADK tool function，直接用
- `tools_common.knowledge_tools.search_knowledge_base` — RAG factory（需按 feed-copilot Dify 配置调用）
- `core.configs.config.DIFF_ENV_CONFIG` — 已解析的 YAML dict，feed-copilot config 从中取 domain URL

### Established Patterns（Phase 1-5 确立）

- MIGRATE_AS_IS 工具迁移：仅改 import 路径前缀，不改逻辑
- Lazy import + try/except 降级（D-19 模式）— config_center 相关 import
- `resp.model_dump()` 替代 `jsonable_encoder` — D-13 模式（Phase 2, 3 已应用）
- 模块级单例：`router.py` 在模块级创建 `router` 对象（不用 factory function）
- `__init__.py` 做公开导出，不含业务逻辑

### Integration Points

- `apps/gateway/main.py` — 需添加 `from feed_copilot.router import router as feed_copilot_router; app.include_router(feed_copilot_router)`（替换 Phase 5 预留注释）
- `cmd/run_adk.sh` — 应引用 `apps.feed_copilot.agent:root_agent`（如需 adk web 调试）
- `apps/feed-copilot/pyproject.toml` — 已由 Phase 1 创建占位符，需添加实际依赖

</code_context>

<specifics>
## Specific Ideas

- `agent.py` 需同时暴露 `root_agent`（供 `adk web`）和 `adk_agent`（供 `router.py`）— 与旧代码 `feed_copilot/agent.py` 暴露 `root_agent` 的 ADK 调试模式保持一致
- `router.py` 聚合方式：创建父 `APIRouter`，用 `include_router()` 挂载四个子路由后暴露 `router` — 网关只需一次 `app.include_router(feed_copilot_router)`
- `recommend_service.py` 中 `newrelic.agent.function_trace()` 保留（agent_framework 已加 newrelic 依赖）
- `search_help_articles` 需要用 feed-copilot 的 Dify 配置调用 `search_knowledge_base` factory — `tools/__init__.py` 中实例化

</specifics>

<deferred>
## Deferred Ideas

- Main Agent 意图路由 — Out of Scope（PROJECT.md 明确，v2 Requirements MAIN-01）
- Feature flag 验证（`feature_verify_fn`）— `create_chat_router` 支持此参数，但 Feed Copilot 当前 `feature_verify_fn=None`；如需启用留待后续迭代
- `adk web` 完整调试配置（`cmd/run_adk.sh` 路径确认）— Phase 7 集成测试时验证

</deferred>

---

*Phase: 06-apps-feed-copilot*
*Context gathered: 2026-03-26*
