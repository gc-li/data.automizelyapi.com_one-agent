# Roadmap: One Agent

**Milestone:** v1 — Python Monorepo 初始化
**Created:** 2026-03-26
**Goal:** 将 Feed Copilot 单体应用重构为符合设计文档的 Python Monorepo Multi-Agent 架构，为后续扩展 Sub Agent 奠定基础。

---

## Phase 1 — Monorepo 脚手架与开发工具链

**Goal:** 建立完整的 Python Monorepo 项目结构，配置 Poetry Workspace、开发工具链和部署配置。

**Requirements:** MONO-01 ~ MONO-07

**Plans:**

### Plan 1.1 — Poetry Workspace 根配置
- 创建根级 `pyproject.toml`，声明 workspace members（`packages/core`、`packages/agent-framework`、`packages/tools-common`、`apps/gateway`、`apps/feed-copilot`）
- 配置共享 dev 依赖（pytest、ruff、mypy）
- 创建 `poetry.lock`

### Plan 1.2 — 目录结构初始化
- 创建完整目录树：`apps/`（gateway、feed-copilot、sub-agent-2 占位、sub-agent-3 占位）、`packages/`（core、agent-framework、tools-common）、`conf/`、`cmd/`、`tests/`、`data/`
- 每个目录添加 `__init__.py` 或 `README.md` 占位

### Plan 1.3 — 开发工具配置
- 从旧代码库迁移 `.pre-commit-config.yaml`（ruff lint/format、mypy）
- 创建 `Makefile`（install、lint、format、test、run-server、run-adk 目标）
- 创建 `.gitignore`（Python、Poetry、.venv、.env、IDE、__pycache__）
- 创建 `.env.adk.sample`（ADK 调试模式默认 Header 模板）

### Plan 1.4 — 部署与环境配置
- 从旧代码库迁移 `Dockerfile`（更新 COPY 路径适配新结构）
- 从旧代码库迁移 `conf/logging.conf`、`conf/newrelic.ini`
- 创建 `conf/env/` 配置文件（local.yaml.example、testing.yaml、staging.yaml、production.yaml）—— 迁移旧配置并按新架构调整 key 命名
- 从旧代码库迁移 `cmd/run_server.sh`、`cmd/run_adk.sh`（更新入口路径）

**UAT:**
- [ ] `poetry install` 在根目录执行成功，所有 workspace members 安装完毕
- [ ] `pre-commit run --all-files` 通过（无代码文件时跳过，有代码后验证）
- [ ] 目录结构与设计文档 100% 一致
- [ ] `conf/env/local.yaml.example` 包含所有必填环境变量字段

---

## Phase 2 — packages/core/ — 共享基础设施层

**Goal:** 提取并迁移所有共享基础设施模块到 `packages/core/`，建立无业务逻辑的纯基础设施层。

**Requirements:** CORE-01 ~ CORE-12

**Plans:**

### Plan 2.1 — 客户端迁移
- `clients/http_client.py` — 从旧代码库直接迁移（MIGRATE_AS_IS），更新模块导入路径
- `clients/llm_gateway_client.py` — 从 `aigc_client.py` 迁移重命名（MIGRATE_ADAPT），更新为读取 core 配置中的 LLM Gateway URL

### Plan 2.2 — 常量、异常与 Schema
- `constants/constant.py`、`constants/http_code.py`、`constants/business_code.py` — 直接迁移
- `exceptions/business_error_exception.py`、`exceptions/internal_error_exception.py` — 直接迁移
- `schemas/response.py` — 直接迁移（Meta、StandardResponse、Error 通用模型）
- `schemas/request.py` — 迁移适配（泛化类名，如 `FeedbackRequest` 替代 `FeedbackRequestData`）
- `schemas/dataflow.py` — 迁移适配（清理 Feed 专属字段）

### Plan 2.3 — 工具函数迁移
- `utils/log.py`、`utils/cpu.py`、`utils/io.py`、`utils/header.py`、`utils/gcs.py` — 直接迁移
- `utils/context.py` — 迁移适配（MIGRATE_ADAPT）：扩展 `RequestContext` 添加 A2A 上下文字段（trace_id、a2a_session_id），保持 ContextVar 模式

### Plan 2.4 — 核心配置与 pyproject.toml
- `configs/config.py` — 提取 core 部分（DEFAULT_REQUEST_TIMEOUT、DEFAULT_RETRY、GCS_PROJECT、GCS_BUCKET、LLM_GATEWAY_BASE_URL）
- `configs/config_center.py` — 迁移泛化（从 GCP 服务账户加载 credentials，移除 Feed 专属逻辑）
- 创建 `pyproject.toml`（包名 `one-agent-core`，最小依赖：httpx、pyyaml、google-cloud-storage、pydantic）
- 创建 `packages/core/__init__.py`

**UAT:**
- [ ] `from one_agent_core.clients.http_client import HttpClient` 在 Python 中导入成功
- [ ] `from one_agent_core.constants.constant import HeaderKey` 导入成功
- [ ] `from one_agent_core.utils.context import RequestContext` 导入成功，RequestContext 包含 A2A 字段
- [ ] packages/core/ 无任何 Feed Copilot 业务逻辑（grep 验证）
- [ ] `packages/core/` 内无对 `apps/` 的导入（单向依赖验证）

---

## Phase 3 — packages/agent-framework/ — ADK 框架封装层

**Goal:** 构建可复用的 ADK 框架层，提取 Agent 组装工厂、泛化 Chat 流程和通用路由。

**Requirements:** FWRK-01 ~ FWRK-15

**Plans:**

### Plan 3.1 — 模型适配器与插件
- `models/custom_gemini.py` — 直接迁移（自定义 Gemini ADK 模型，读取 core LLM Gateway 配置）
- `plugins/llm_cost_headers_plugin.py` — 迁移适配（验证 ADK 插件接口兼容性）

### Plan 3.2 — Agent Factory 与异常处理
- `handlers/agent_factory.py` — **新建**，从旧 `chat_handler.py` 提取 ADK agent 组装逻辑，移除硬编码 Feed 工具列表：
  ```python
  def create_agent(name, model, tools, instruction_fn, before_model_callbacks=None) -> LlmAgent
  ```
- `handlers/exception_handler.py` — 迁移适配（更新导入路径，泛化错误格式）

### Plan 3.3 — 通用服务层（泛化）
- `services/chat_service.py` — 迁移重构（MIGRATE_REFACTOR）：
  - 移除 Feed 专属 Feature 检查（`_verify_feature` 改为可插拔的 feature_checker 参数）
  - 保留 Header 校验、上下文注入、ADK runner 调用、AG-UI SSE 流式响应
- `services/session_service.py` — 迁移适配（泛化会话查询，移除 Feed URL 硬编码）
- `services/feedback_service.py` — 迁移适配（泛化反馈逻辑，移除 Feed URL 硬编码）

### Plan 3.4 — 通用路由层
- `routers/chat_router.py` — 迁移重构（路径参数化，供各 Sub Agent 注册时传入路径前缀）
- `routers/session_router.py`、`routers/feedback_router.py` — 迁移适配（泛化路径）
- `routers/health_router.py` — 从 `whoami_router.py` 重命名迁移（`GET /v1/whoami`）

### Plan 3.5 — 框架配置与 Prompt 加载器
- `configs/config.py` — 框架级配置（LANGFUSE_HOST/KEY、SESSION_SERVICE_URL、PGVECTOR_DATABASE_URL）
- `configs/langfuse.py` — 迁移适配（Langfuse 客户端初始化）
- `configs/prompt_loader.py` — 迁移重构：泛化为 `load_agent_prompt(agent_name, env)` 接口，移除 Feed 专属 prompt 名称
- `configs/prompt.py` — 仅保留通用 Prompt 数据模型（AgentInstruction dataclass）
- `pyproject.toml`（包名 `one-agent-framework`，依赖：one-agent-core、google-adk、ag-ui-protocol、langfuse）

**UAT:**
- [ ] `from one_agent_framework.handlers.agent_factory import create_agent` 导入成功
- [ ] `create_agent(name="test", model=..., tools=[], instruction_fn=lambda ctx: "test")` 返回有效 LlmAgent
- [ ] `chat_service.py` 无任何 Feed Copilot 专属逻辑（grep `feed_copilot` 返回空）
- [ ] `load_agent_prompt("feed_copilot")` 调用不报错（Langfuse 连接失败时回退到本地文件）
- [ ] `packages/agent-framework/` 内无对 `apps/` 的导入（单向依赖验证）

---

## Phase 4 — packages/tools-common/ — 跨 Agent 通用工具

**Goal:** 提取所有 Sub Agent 可复用的通用工具到 `packages/tools-common/`。

**Requirements:** TOOL-01 ~ TOOL-04

**Plans:**

### Plan 4.1 — General Tools 拆分
- `general_tools.py` — 从旧 `tools/general_tools.py` 提取 `detect_jailbreak`（ADK before_model_callback），移除 Feed 上下文依赖
- `ui_tools.py` — 从旧 `tools/general_tools.py` 提取 `display_followup_questions`（AG-UI CUSTOM 事件），泛化为接受任意问题列表

### Plan 4.2 — Knowledge Tools RAG 抽象
- `knowledge_tools.py` — 迁移重构（MIGRATE_REFACTOR）：
  - 创建 `RagBackend` 抽象基类（`search(query, org_id, top_k) -> list[str]`）
  - 实现 `DifyRagBackend`（迁移旧代码 Dify 调用逻辑）
  - 提供 `search_knowledge_base(query)` ADK Tool 函数
- `pyproject.toml`（包名 `one-agent-tools-common`，依赖：one-agent-core、one-agent-framework）

**UAT:**
- [ ] `from one_agent_tools_common.general_tools import detect_jailbreak` 导入成功
- [ ] `from one_agent_tools_common.knowledge_tools import search_knowledge_base` 导入成功
- [ ] `detect_jailbreak` 可作为 ADK `before_model_callback` 注册到 LlmAgent
- [ ] `knowledge_tools.py` RAG 后端可通过依赖注入替换（DifyRagBackend 可换成 CustomRagBackend）

---

## Phase 5 — apps/gateway/ — 公共 HTTP 入口

**Goal:** 创建薄层 HTTP Gateway，注册所有 Sub Agent 路由，处理公共中间件和启动初始化。

**Requirements:** GW-01 ~ GW-05

**Plans:**

### Plan 5.1 — Gateway 入口与初始化
- `main.py` — 从旧 `app/main.py` 迁移适配：创建 FastAPI 实例，调用 `initialize()`，注册 health_router，预留 Sub Agent router 注册位置
- `initialize.py` — 从旧 `app/initialize.py` 迁移适配：保留 NewRelic 初始化、GCP Service Account 凭据写入逻辑

### Plan 5.2 — 中间件与部署配置
- `middleware/__init__.py` — CORS 中间件、请求日志中间件
- `configs/gunicorn.py` — 直接迁移（WSGI 服务器配置，更新 application 路径）
- `pyproject.toml`（包名 `one-agent-gateway`，依赖：one-agent-framework、FastAPI、uvicorn、gunicorn、newrelic）

**UAT:**
- [ ] `uvicorn apps.gateway.main:app` 启动无报错，`GET /v1/whoami` 返回 200
- [ ] Gateway 仅包含中间件和路由注册，无业务逻辑（代码 review 验证）
- [ ] 注册新的 Sub Agent Router 只需在 `main.py` 新增一行 `app.include_router()`

---

## Phase 6 — apps/feed-copilot/ — Feed Copilot Sub Agent

**Goal:** 将旧代码库 Feed Copilot 业务逻辑迁移为符合新架构的第一个 Sub Agent，并在 Gateway 中注册。

**Requirements:** FC-01 ~ FC-16

**Plans:**

### Plan 6.1 — Agent 定义与路由
- `agent.py` — 使用 `agent_factory.create_agent()` 组装 Feed Copilot ADK Agent，注册所有 Feed 专属工具 + tools-common 工具
- `router.py` — 注册 Feed Copilot 专属路由（`POST /feed-copilot/admin/v1/chat`、`GET /feed-copilot/admin/v1/sessions`、`POST /feed-copilot/admin/v1/feedback`、`POST /feed-copilot/admin/v1/recommend-attributes`）
- 在 `apps/gateway/main.py` 注册 feed-copilot router

### Plan 6.2 — 工具迁移（业务逻辑保留）
- 从旧代码库直接迁移到 `apps/feed-copilot/tools/`：
  - `product_listing_tools.py`、`product_listing_update_tools.py`、`product_listing_task_tools.py`
  - `product_listing_recommend_tools.py`、`products_center_tools.py`、`products_center_update_tools.py`
  - `feed_events_tools.py`、`plan_tools.py`、`base_query.py`、`helpers.py`
- 更新所有工具内的导入路径（从 `app.configs` → `apps.feed_copilot.configs`，从 `app.utils` → `one_agent_core.utils`）

### Plan 6.3 — 服务与配置
- `services/recommend_service.py` — 从旧代码库迁移，更新导入路径
- `configs/config.py` — 提取 Feed 专属配置（PRODUCT_LISTINGS_BASE_URL、PRODUCTS_CENTER_BASE_URL、FEED_FEATURE_CODE）
- `configs/prompt.py` — Feed Copilot Prompt 加载（调用 agent-framework 的 `load_agent_prompt("feed_copilot")`）
- `prompts/agent_instruction.md` — 从旧 `app/configs/prompts/` 迁移 Agent 系统 Prompt
- `pyproject.toml`（包名 `one-agent-feed-copilot`，依赖：one-agent-framework、one-agent-tools-common）

**UAT:**
- [ ] `POST /feed-copilot/admin/v1/chat` 返回 AG-UI SSE 流式响应（携带必要 Headers）
- [ ] `GET /feed-copilot/admin/v1/sessions` 返回会话列表
- [ ] `POST /feed-copilot/admin/v1/feedback` 成功接受评分
- [ ] Feed Copilot 工具在 agent.py 中全部注册（与旧代码库工具数量一致）
- [ ] `apps/feed-copilot/` 无对 `packages/core/` 外的跨 Sub Agent 导入（架构约束验证）

---

## Phase 7 — 集成测试与 CI

**Goal:** 建立测试框架，覆盖 packages 单元测试和 apps 集成测试，配置 CI 工作流。

**Requirements:** TEST-01 ~ TEST-06

**Plans:**

### Plan 7.1 — packages 单元测试
- `tests/packages/test_core.py` — 测试 HTTP Client 重试逻辑、RequestContext 创建、Schema 序列化/反序列化
- `tests/packages/test_agent_framework.py` — 测试 agent_factory 创建 LlmAgent、chat_service Header 校验逻辑、prompt_loader fallback 机制
- `tests/packages/test_tools_common.py` — 测试 detect_jailbreak mock 调用、knowledge_tools RAG 后端 mock

### Plan 7.2 — apps 集成测试
- `tests/apps/test_feed_copilot.py` — FastAPI TestClient 测试 `/feed-copilot/admin/v1/chat`（mock ADK runner）、`/feed-copilot/admin/v1/sessions`、`/feed-copilot/admin/v1/feedback`
- `tests/apps/test_gateway.py` — 测试 Gateway 健康检查 `GET /v1/whoami`、路由注册验证

### Plan 7.3 — CI 配置
- 从旧代码库迁移 `.github/workflows/pytest.yml`，更新测试命令（`poetry run pytest tests/`）
- 配置 coverage 报告（`--cov=packages --cov=apps --cov-report=term-missing`）
- 更新 CI 缓存配置（Poetry workspace）

**UAT:**
- [ ] `poetry run pytest tests/` 全部通过（至少 15 个测试用例）
- [ ] `poetry run pytest tests/ --cov=packages --cov-report=term-missing` 覆盖率 ≥ 60%
- [ ] CI workflow 在 push 时自动触发并通过
- [ ] 无 flaky tests（连续运行 3 次全部通过）

---

## Summary

| Phase | Goal | Requirements | Status |
|-------|------|-------------|--------|
| Phase 1 | Monorepo 脚手架与工具链 | MONO-01~07 | Pending |
| Phase 2 | packages/core/ 基础设施 | CORE-01~12 | Pending |
| Phase 3 | packages/agent-framework/ | FWRK-01~15 | Pending |
| Phase 4 | packages/tools-common/ | TOOL-01~04 | Pending |
| Phase 5 | apps/gateway/ | GW-01~05 | Pending |
| Phase 6 | apps/feed-copilot/ | FC-01~16 | Pending |
| Phase 7 | 集成测试与 CI | TEST-01~06 | Pending |

**Dependency Order:**
```
Phase 1 (Scaffolding)
  └── Phase 2 (core)
        └── Phase 3 (agent-framework) ─┐
        └── Phase 4 (tools-common) ────┤
                                       └── Phase 5 (gateway)
                                           └── Phase 6 (feed-copilot)
                                                 └── Phase 7 (tests)
```

---
*Roadmap created: 2026-03-26*
*Last updated: 2026-03-26 after initialization*
