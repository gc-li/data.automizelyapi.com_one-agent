# Requirements: One Agent

**Defined:** 2026-03-26
**Core Value:** 各业务域 Sub Agent 能独立迭代，同时共享同一套基础设施，使平台可无限扩展且易于调试。

## v1 Requirements

### Monorepo Structure

- [x] **MONO-01**: 根级 `pyproject.toml` 声明 Poetry Workspace，包含所有 `apps/` 和 `packages/` 成员
- [x] **MONO-02**: 目录结构符合设计文档：`apps/`、`packages/`、`conf/`、`cmd/`、`tests/`、`data/`
- [x] **MONO-03**: pre-commit hooks 配置（ruff lint/format、mypy type check）
- [x] **MONO-04**: Makefile 提供常用命令（install、lint、test、run）
- [x] **MONO-05**: Dockerfile 支持容器化部署
- [x] **MONO-06**: `.gitignore` 覆盖 Python、Poetry、环境文件、IDE 文件
- [x] **MONO-07**: `conf/env/` 包含 local/testing/staging/production 环境配置模板

### Core Package (packages/core/)

- [x] **CORE-01**: `clients/http_client.py` — 通用异步/同步 HTTP 客户端，含重试和超时
- [x] **CORE-02**: `clients/llm_gateway_client.py` — LLM Gateway API 客户端（从 aigc_client 迁移重命名）
- [x] **CORE-03**: `constants/` — 公共常量（Header Key、HTTP Code、Business Code）
- [x] **CORE-04**: `exceptions/` — 统一异常类（BusinessError、InternalError 及子类）
- [x] **CORE-05**: `schemas/request.py` — 通用请求模型（FeedbackRequest 等泛化版）
- [x] **CORE-06**: `schemas/response.py` — 统一响应包络（Meta、StandardResponse、Error）
- [x] **CORE-07**: `schemas/dataflow.py` — 内部数据流模型
- [x] **CORE-08**: `utils/context.py` — RequestContext（扩展 A2A 上下文字段）
- [x] **CORE-09**: `utils/` — log、cpu、io、header、gcs 工具函数（直接迁移）
- [x] **CORE-10**: `configs/config.py` — 核心基础环境变量（timeout、GCS、LLM Gateway URL）
- [x] **CORE-11**: `configs/config_center.py` — GCP 凭据加载（泛化）
- [x] **CORE-12**: `pyproject.toml` — 最小依赖声明（httpx、pyyaml、google-cloud-storage）

### Agent Framework Package (packages/agent-framework/)

- [x] **FWRK-01**: `models/custom_gemini.py` — 自定义 Gemini 模型适配器（LLM Gateway 接入）
- [x] **FWRK-02**: `plugins/llm_cost_headers_plugin.py` — LLM 成本 Headers ADK 插件
- [x] **FWRK-03**: `handlers/agent_factory.py` — Agent 组装工厂（从 chat_handler 提取，移除 Feed 专属工具列表）
- [x] **FWRK-04**: `handlers/exception_handler.py` — FastAPI 路由异常处理（通用版）
- [x] **FWRK-05**: `services/chat_service.py` — 通用 Chat 流程（Header 校验 → 上下文注入 → ADK 调用 → SSE 流式响应）
- [x] **FWRK-06**: `services/session_service.py` — 会话列表/事件查询（泛化）
- [x] **FWRK-07**: `services/feedback_service.py` — 用户反馈评分与 Langfuse Trace 关联（泛化）
- [x] **FWRK-08**: `routers/chat_router.py` — 可复用 Chat 路由模板（路径参数化）
- [x] **FWRK-09**: `routers/session_router.py` — 会话路由（泛化路径）
- [x] **FWRK-10**: `routers/feedback_router.py` — 反馈路由（泛化路径）
- [x] **FWRK-11**: `routers/health_router.py` — 健康检查端点 `GET /v1/whoami`
- [x] **FWRK-12**: `configs/config.py` — 框架级配置（Langfuse、Session Service URL、Feature Flag Key）
- [x] **FWRK-13**: `configs/langfuse.py` — Langfuse 客户端初始化
- [x] **FWRK-14**: `configs/prompt_loader.py` — 泛化 Langfuse Prompt 加载器（按 agent_name 加载）
- [x] **FWRK-15**: `pyproject.toml` — 依赖 core、google-adk、ag-ui-protocol、langfuse

### Tools Common Package (packages/tools-common/)

- [x] **TOOL-01**: `general_tools.py` — Jailbreak Detection（`detect_jailbreak` ADK before_model_callback）
- [x] **TOOL-02**: `ui_tools.py` — Followup 问题显示工具（`display_followup_questions`，从 general_tools 拆分）
- [x] **TOOL-03**: `knowledge_tools.py` — RAG 知识库检索工具（泛化 RAG 接口，支持多后端）
- [x] **TOOL-04**: `pyproject.toml` — 依赖 core package

### Gateway Application (apps/gateway/)

- [x] **GW-01**: `main.py` — FastAPI 应用入口，注册所有 Sub Agent 路由
- [x] **GW-02**: `initialize.py` — 启动初始化（NewRelic、GCP Service Account 凭据写入）
- [x] **GW-03**: `middleware/` — 公共中间件（CORS、请求日志）
- [x] **GW-04**: `configs/gunicorn.py` — Gunicorn WSGI 服务器配置
- [x] **GW-05**: `pyproject.toml` — 依赖 agent-framework、FastAPI、uvicorn、gunicorn

### Feed Copilot Sub Agent (apps/feed-copilot/)

- [x] **FC-01**: `agent.py` — ADK Agent 定义，使用 agent_factory 组装，注册所有 Feed 专属工具
- [x] **FC-02**: `router.py` — Feed Copilot 专属路由（/feed-copilot/admin/v1/chat 等）
- [x] **FC-03**: `tools/product_listing_tools.py` — 商品 Listing 查询工具（迁移自旧代码库）
- [x] **FC-04**: `tools/product_listing_update_tools.py` — 商品 Listing 更新工具
- [x] **FC-05**: `tools/product_listing_task_tools.py` — 批量任务管理工具
- [x] **FC-06**: `tools/product_listing_recommend_tools.py` — 属性推荐工具
- [x] **FC-07**: `tools/products_center_tools.py` — Products Center 查询工具
- [x] **FC-08**: `tools/products_center_update_tools.py` — Products Center 写入工具
- [x] **FC-09**: `tools/feed_events_tools.py` — Feed Events 查询工具
- [x] **FC-10**: `tools/plan_tools.py` — Plan 管理工具
- [x] **FC-11**: `tools/base_query.py` + `tools/helpers.py` — 工具基类和数据转换工具
- [x] **FC-12**: `services/recommend_service.py` — 属性推荐业务逻辑
- [x] **FC-13**: `configs/config.py` — Feed Copilot 专属配置（业务服务 URL、Feature Code）
- [x] **FC-14**: `configs/prompt.py` — Feed Copilot Agent Instruction 加载
- [x] **FC-15**: `prompts/agent_instruction.md` — Agent 系统 Prompt（Markdown，Langfuse fallback）
- [x] **FC-16**: `pyproject.toml` — 依赖 agent-framework、tools-common

### Integration & Testing

- [ ] **TEST-01**: `tests/packages/test_core.py` — packages/core 单元测试
- [ ] **TEST-02**: `tests/packages/test_agent_framework.py` — packages/agent-framework 单元测试
- [ ] **TEST-03**: `tests/packages/test_tools_common.py` — packages/tools-common 单元测试
- [ ] **TEST-04**: `tests/apps/test_feed_copilot.py` — Feed Copilot 集成测试
- [ ] **TEST-05**: `tests/apps/test_gateway.py` — Gateway 路由注册测试
- [x] **TEST-06**: `.github/workflows/pytest.yml` — CI 自动化测试工作流

## v2 Requirements

### Main Agent

- **MAIN-01**: Main Agent 意图识别与 A2A 路由（分发到对应 Sub Agent）
- **MAIN-02**: apps/gateway/ 集成 Main Agent 作为顶级路由入口
- **MAIN-03**: `/one-agent/admin/v1/chat` 端点（通过 Main Agent 统一入口）

### Additional Sub Agents

- **SA-01**: apps/tracking-agent/ — Tracking 产品线 Sub Agent
- **SA-02**: apps/returns-agent/ — Returns 产品线 Sub Agent
- **SA-03**: apps/shipping-agent/ — Shipping 产品线 Sub Agent

### Advanced Features

- **ADV-01**: Code Sandbox 集成（隔离代码执行）
- **ADV-02**: A2UI 协议支持（前端自定义组件渲染）
- **ADV-03**: PGVector 直连（Memory / Hybrid Search）

## v1.1 Requirements

**Milestone:** v1.1 — Returns Sub Agent Chat
**Goal:** 在 apps/ 中实现 sub-agent-3（Returns Agent），继承 BaseAgent，提供 Chat SSE 流式接口，并在 Gateway 注册路由

### Sub Agent 结构

- [ ] **RET-01**: User can install sub-agent-3 as a Poetry workspace member — apps/sub-agent-3/ 目录含 pyproject.toml，声明 agent-framework、tools-common、core 依赖，`poetry install` 成功解析

### Agent 实现

- [ ] **RET-02**: User can invoke ReturnsAgent — 继承 BaseAgent，覆写 get_instruction() 返回 Returns 业务 prompt，build() 返回有效 LlmAgent
- [ ] **RET-03**: Returns prompt 文件存在于 apps/sub-agent-3/sub_agent_3/prompts/agent_instruction.md（Markdown 格式，与 feed_copilot 模式一致，支持 Langfuse fallback）

### Chat 接口

- [ ] **RET-04**: User can send chat messages via POST /returns/admin/v1/chat — 携带合法 Headers 返回 AG-UI SSE 流式响应
- [ ] **RET-05**: Gateway 启动时 /returns/admin/v1/chat 可访问 — apps/gateway/main.py 注册 returns 路由

### 测试

- [ ] **RET-06**: ReturnsAgent 单元测试通过 — 继承 BaseAgent 验证、build() 返回有效 LlmAgent
- [ ] **RET-07**: POST /returns/admin/v1/chat 集成测试通过 — Header 校验、异常处理、SSE 响应格式验证

## Future Requirements (v1.2+)

### Returns Sub Agent 扩展

- **RET-FUT-01**: Session 管理接口（GET/DELETE /returns/admin/v1/sessions）
- **RET-FUT-02**: Feedback 接口（POST /returns/admin/v1/feedback）
- **RET-FUT-03**: Returns 业务专属工具（退货状态查询、退款处理等）

## Out of Scope

| Feature | Reason |
|---------|--------|
| Main Agent 路由层 | 第一阶段验证架构可行性，Main Agent 逻辑独立规划 |
| Tracking/Returns/Shipping Sub Agents | 仅在 apps/ 创建占位符目录，业务逻辑后续迭代 |
| Kong API Gateway 配置 | 基础设施层，由运维团队管理 |
| App Center CI/CD 流水线 | 基础设施层，由运维团队管理 |
| 前端 CopilotKit 实现 | 本仓库仅负责后端 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| MONO-01 ~ MONO-07 | Phase 1 | Pending |
| CORE-01 ~ CORE-12 | Phase 2 | Pending |
| FWRK-01 ~ FWRK-15 | Phase 3 | Pending |
| TOOL-01 ~ TOOL-04 | Phase 4 | Pending |
| GW-01 ~ GW-05 | Phase 5 | Pending |
| FC-01 ~ FC-16 | Phase 6 | Pending |
| TEST-01 ~ TEST-06 | Phase 7 | Pending |
| RET-01, RET-02, RET-03 | Phase 8 | Pending |
| RET-04, RET-05 | Phase 9 | Pending |
| RET-06, RET-07 | Phase 10 | Pending |

**Coverage:**
- v1 requirements: 59 total
- Mapped to phases: 59
- v1.1 requirements: 7 total (RET-01 ~ RET-07)
- Mapped to phases: 7
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-26*
*Last updated: 2026-03-27 — v1.1 traceability added (Phases 8-10)*
