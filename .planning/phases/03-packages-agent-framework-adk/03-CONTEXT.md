# Phase 3: packages/agent-framework ADK 框架层 - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

将旧代码库的 handlers/services/routers/configs/models/plugins 提取并泛化为 `packages/agent_framework/`，去除所有 Feed Copilot 专属逻辑，使任意 Sub Agent 均可通过调用 `create_agent()` 组装 LlmAgent 并接入统一路由、Chat 流程和 Langfuse 可观测性。

**范围：** `packages/agent_framework/` 下的所有模块（FWRK-01 ~ FWRK-15）。

**不在此阶段：**
- `packages/tools-common/` — Jailbreak、RAG 等工具（Phase 4）
- `apps/gateway/` — HTTP 入口注册（Phase 5）
- `apps/feed-copilot/` — Feed 业务工具和 Sub Agent 组装（Phase 6）
- `schemas/dataflow.py` — 已在 Phase 2 gap closure 完成，位于 `packages/core/schemas/dataflow.py`，Phase 3 无需重建

</domain>

<decisions>
## Implementation Decisions

### Agent Factory API (FWRK-03)
- **D-01:** `create_agent()` 返回 `LlmAgent`（对齐 REQUIREMENTS SC-2："返回有效 LlmAgent"）
- **D-02:** 签名：`create_agent(name: str, model: CustomGemini, tools: list, instruction_fn: Callable, before_model_callback: list = None, plugins: list = None) -> LlmAgent`
- **D-03:** `App` 和 `ADKAgent` 的组装在 `ChatService` 内部完成（不在 factory 中）——factory 专注 LlmAgent 配置，ChatService 负责 ADK 运行时连接
- **D-04:** `session_service = HttpSessionService()` 在 `agent_framework.services.session_service` 模块级惰性单例，由 ChatService 内部引用，不暴露给 Sub Agent

[auto] Agent Factory API — Q: "create_agent() 返回什么？" → Selected: "LlmAgent only" (recommended default)
[auto] Session Service — Q: "HttpSessionService 在哪里初始化？" → Selected: "framework 模块级单例" (recommended default)

### ChatService Feature Verification (FWRK-05)
- **D-05:** `ChatService.do_service(input_data, req, feature_verify_fn=None)` 接受可选异步回调
- **D-06:** 若 `feature_verify_fn` 不为 None，则在处理前调用 `await feature_verify_fn(req)`；若为 None，跳过验证
- **D-07:** Feed Copilot 在调用 `ChatService.do_service()` 时注入自己的 `_verify_copilot_feature` 回调
- **D-08:** Framework 内不得硬编码任何业务服务 URL（D-18 原则延伸）

[auto] Feature Verification — Q: "框架如何处理业务特性验证？" → Selected: "optional callable injection" (recommended default)

### Router Path Parameterization (FWRK-08, FWRK-09, FWRK-10, FWRK-11)
- **D-09:** 路由工厂函数：`create_chat_router(prefix: str)`, `create_session_router(prefix: str)`, `create_feedback_router(prefix: str)`
- **D-10:** 每个工厂函数返回已配置 `route_class = RouteExceptionHandler` 的 `APIRouter` 实例，路径为 `{prefix}/chat`、`{prefix}/sessions`、`{prefix}/feedback`
- **D-11:** `health_router.py` 路径固定为 `GET /v1/whoami`（无前缀参数化需求，直接 MIGRATE_ADAPT）
- **D-12:** Sub Agent 调用工厂函数时传入自己的路径前缀（如 `/feed-copilot/admin/v1`），得到已配置的 APIRouter

[auto] Router Parameterization — Q: "Sub Agent 如何定义 URL 路径？" → Selected: "router factory functions with prefix param" (recommended default)

### Prompt Loader API (FWRK-14)
- **D-13:** 保留 `load_prompt(name: str) -> str` 作为底层函数（从旧代码库 MIGRATE_ADAPT）
- **D-14:** 新增 `load_agent_prompt(agent_name: str, local_fallback_path: str = None) -> str` 包装函数
  - Langfuse 环境：key 为 `{agent_name}-agent-instruction`（连字符）
  - 本地环境：读取 `local_fallback_path`（由调用方传入，指向 `apps/{agent}/prompts/agent_instruction.md`）
  - 若 `local_fallback_path` 为 None 且为本地环境，抛出 `FileNotFoundError`
- **D-15:** `APP_ENV` 判断逻辑从 `core.configs.config` 导入（已在 Phase 2 建立）

[auto] Prompt Loader — Q: "如何泛化多 agent prompt 加载？" → Selected: "load_agent_prompt(agent_name, local_fallback_path)" (recommended default)

### Config Scope (FWRK-12, FWRK-13)
- **D-16:** `agent_framework/configs/config.py` 只包含框架级基础设施配置：`LANGFUSE_BASE_URL`、`LANGFUSE_SECRET_KEY`、`LANGFUSE_PUBLIC_KEY`、`SESSION_SERVICE_URL`、`FEATURE_FLAG_KEY`（从旧代码库 `configs/config.py` 的 Langfuse 和 session 部分提取）
- **D-17:** `LANGFUSE_*` 变量从 `conf/env/*.yaml` 的 `langfuse.domain` + 环境变量读取（对齐旧代码库模式）
- **D-18:** `AGENT_NAME` 不在 framework config 中——各 Sub Agent 自己持有

[auto] Config Scope — Q: "哪些配置进入 agent_framework config？" → Selected: "Langfuse + Session Service URL only" (recommended default)

### models/custom_gemini.py 和 plugins/llm_cost_headers_plugin.py (FWRK-01, FWRK-02)
- **D-19:** `custom_gemini.py` — MIGRATE_AS_IS（无业务逻辑，仅更新导入路径：`from core.utils.context import get_request_context`）
- **D-20:** `llm_cost_headers_plugin.py` — MIGRATE_AS_IS（更新导入路径）

### exception_handler.py (FWRK-04)
- **D-21:** MIGRATE_ADAPT：更新所有旧路径导入（`from configs.*` → `from agent_framework.configs.*`，`from core.*`）；保留 `fastapi.encoders.jsonable_encoder`（framework 已依赖 FastAPI）

### Claude's Discretion
- `HttpSessionService` 的初始化时机（模块加载时 vs 首次调用时惰性初始化）——由 Claude 决定，以不影响本地测试为准
- `create_chat_router` 等工厂函数是否需要接受 `chat_service_cls` 参数（依赖注入）还是直接使用 `ChatService`——Claude 可根据 FastAPI 最佳实践决定
- 旧代码中 `from google.adk.apps import App` 和 `ADKAgent.from_app()` 等 ADK 版本兼容性处理由 Claude 参照已安装的 `google-adk>=1.20` 版本决定

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 旧代码库（迁移源）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/handlers/chat_handler.py` — Agent 组装原文（MIGRATE_REFACTOR → agent_factory）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/handlers/exception_handler.py` — 异常处理原文（MIGRATE_ADAPT）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/services/chat_service.py` — Chat 流程原文（MIGRATE_ADAPT：泛化 feature verify）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/services/session_service.py` — 会话服务原文（MIGRATE_ADAPT：泛化 agent_name）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/services/feedback_service.py` — 反馈服务原文（MIGRATE_ADAPT：泛化 feature verify）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/routers/chat_router.py` — Chat 路由原文（MIGRATE_REFACTOR → 工厂函数）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/routers/session_router.py` — 会话路由原文（MIGRATE_REFACTOR → 工厂函数）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/routers/feedback_router.py` — 反馈路由原文（MIGRATE_REFACTOR → 工厂函数）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/routers/whoami_router.py` — 健康检查路由原文（MIGRATE_ADAPT）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/models/custom_gemini.py` — 自定义 Gemini 模型原文（MIGRATE_AS_IS）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/plugins/llm_cost_headers_plugin.py` — LLM 成本 Headers 插件原文（MIGRATE_AS_IS）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/config.py` — 原始配置（提取 Langfuse + session 部分）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/langfuse.py` — Langfuse 初始化原文（MIGRATE_ADAPT）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/prompt_loader.py` — Prompt 加载器原文（MIGRATE_ADAPT + 新增 load_agent_prompt）

### 当前项目配置
- `packages/agent_framework/pyproject.toml` — 框架包配置（依赖已声明：google-adk, ag-ui-protocol, ag-ui-adk, langfuse, fastapi）
- `packages/core/schemas/dataflow.py` — 已完成的 dataflow schema（Phase 2 gap closure，Phase 3 直接导入）
- `conf/env/local.yaml.example` — 确认 Langfuse 和 session service 相关字段名
- `.planning/REQUIREMENTS.md` — FWRK-01 ~ FWRK-15 验收标准

### 关键依赖文档
- `packages/core/` — Phase 3 直接依赖，确认所有 `core.*` 可用导入

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `packages/agent_framework/__init__.py` — 已存在（空），无需重建
- `packages/agent_framework/pyproject.toml` — 已存在，所有依赖已声明（google-adk, ag-ui-protocol, ag-ui-adk, langfuse, fastapi, one-agent-core）
- `packages/core/schemas/dataflow.py` — 已完成，Phase 3 可直接 `from core.schemas.dataflow import Dataflow`

### Established Patterns (from Phase 1-2)
- 模块名使用下划线：`agent_framework`（对应 `packages/agent_framework/`）
- Flat layout：所有模块直接在 `packages/agent_framework/` 下，无嵌套
- 惰性加载 + try/except 降级（D-19 pattern from Phase 2）——Langfuse 初始化也需类似处理
- `from core.utils.context import get_request_context, set_request_context, clear_request_context` 已可用

### Integration Points
- `apps/feed-copilot/` 将 import `from agent_framework.handlers.agent_factory import create_agent`
- `apps/feed-copilot/` 将 import `from agent_framework.routers.chat_router import create_chat_router`
- `apps/gateway/` 将 include Sub Agent 提供的 router（Phase 5）
- `packages/tools-common/` 将依赖 `packages/core`，不依赖 `agent_framework`（Phase 4）
- **[Post-phase, quick-260327-fir]** 新增 `agent_framework.base_agent.BaseAgent` — Sub Agent 继承此基类，调用 `build()` 完成组装，覆写 `get_instruction()` / `dynamic_instructions()` / `tools`；`FeedCopilotAgent(BaseAgent)` 已完成重构

</code_context>

<specifics>
## Specific Ideas

- `load_agent_prompt` 的 Langfuse key 命名约定：`{agent_name}-agent-instruction`（全小写，连字符分隔）
- `create_chat_router(prefix)` 的路径规则：最终路径为 `{prefix}/chat`（不含 `admin/v1`，前缀由 Sub Agent 自行携带）
- Session service 泛化关键点：将旧代码的 `AGENT_NAME` 硬编码替换为传入的 `app_name` 参数
- Feedback service 泛化：`_build_trace_id` 逻辑提取到 ChatService，feedback_service 直接调用

</specifics>

<deferred>
## Deferred Ideas

- `schemas/dataflow.py` — 已在 Phase 2 完成，不需要重复处理
- Sub Agent 扩展文档（新增 Sub Agent 操作指南）— 继承 BaseAgent 后，新 Sub Agent 只需覆写 3 个钩子，未来可补充操作指南
- A2A context 字段扩展 — v2，Main Agent 规划时处理

</deferred>

---

*Phase: 03-packages-agent-framework-adk*
*Context gathered: 2026-03-26*
