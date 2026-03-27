# Roadmap: One Agent

## Overview

将 Feed Copilot 单体应用重构为 Python Monorepo Multi-Agent 架构。按依赖顺序分 7 个阶段：先建脚手架，再逐层提取 packages（core → agent-framework → tools-common），然后组装 apps（gateway → feed-copilot），最后集成测试。v1.1 新增 Chat Sub Agent（Phase 8-9）。

## Phases

- [ ] **Phase 1: Monorepo 脚手架与开发工具链** - 建立完整目录结构、Poetry Workspace、pre-commit、Makefile、Dockerfile 和 conf/ 多环境配置
- [x] **Phase 2: packages/core 共享基础设施** - 提取 HTTP 客户端、常量、异常、Schema、工具函数和核心配置到 packages/core/ (completed 2026-03-26)
- [x] **Phase 3: packages/agent-framework ADK 框架层** - 提取 Agent Factory、泛化 Chat Service、通用路由层和框架配置到 packages/agent-framework/ (completed 2026-03-26)
- [x] **Phase 4: packages/tools-common 通用工具** - 提取 Jailbreak 检测、Followup UI 工具和 RAG 知识库工具到 packages/tools-common/ (completed 2026-03-26)
- [x] **Phase 5: apps/gateway 公共 HTTP 入口** - 创建薄层 Gateway（main.py、initialize.py、中间件、gunicorn 配置） (completed 2026-03-26)
- [x] **Phase 6: apps/feed-copilot Feed Copilot Sub Agent** - 使用 packages 能力组装 Chat Sub Agent（chat/session/feedback），在 Gateway 注册路由 (completed 2026-03-26)
- [ ] **Phase 7: 集成测试与 CI** - 建立测试框架、单元测试、集成测试、GitHub Actions CI
- [ ] **Phase 8: apps/chat Chat Sub Agent 实现** - 新增通用 Chat Sub Agent：目录结构、ChatAgent 继承 BaseAgent、Gateway 路由注册、SSE 流式响应可用
- [ ] **Phase 9: Chat Sub Agent 单元测试** - 覆盖 ChatAgent 组装逻辑与路由注册的单元测试

## Phase Details

### Phase 1: Monorepo 脚手架与开发工具链
**Goal**: 建立完整的 Python Monorepo 项目结构，配置 Poetry Workspace、开发工具链和部署配置，使 `poetry install` 可成功安装所有 workspace 成员
**Depends on**: Nothing (first phase)
**Requirements**: MONO-01, MONO-02, MONO-03, MONO-04, MONO-05, MONO-06, MONO-07
**Success Criteria** (what must be TRUE):
  1. `poetry install` 在根目录执行成功，workspace members 全部解析
  2. `pre-commit run --all-files` 配置存在且 hooks 可运行
  3. 目录结构与设计文档一致：apps/（gateway、feed-copilot、sub-agent-2、sub-agent-3）、packages/（core、agent-framework、tools-common）、conf/、cmd/、tests/、data/
  4. `conf/env/local.yaml.example` 包含所有 7 个必填环境变量字段
  5. `cmd/run_server.sh` 和 `cmd/run_adk.sh` 存在且可执行
**Plans**: 3 plans
Plans:
- [x] 01-01-PLAN.md — Directory structure, Poetry workspace, .gitignore
- [x] 01-02-PLAN.md — Config files, scripts, Makefile, Dockerfile
- [x] 01-03-PLAN.md — Pre-commit hooks and poetry install validation

### Phase 2: packages/core 共享基础设施
**Goal**: 提取并迁移所有共享基础设施模块到 packages/core/，建立无业务逻辑的纯基础设施层，可被所有 packages 和 apps 导入
**Depends on**: Phase 1
**Requirements**: CORE-01, CORE-02, CORE-03, CORE-04, CORE-05, CORE-06, CORE-07, CORE-08, CORE-09, CORE-10, CORE-11, CORE-12
**Success Criteria** (what must be TRUE):
  1. `from core.clients.http_client import HttpClient` 导入成功
  2. `from core.clients.llm_gateway_client import LLMGatewayClient` 导入成功
  3. `from core.utils.context import RequestContext` 导入成功，RequestContext 包含 A2A 上下文字段
  4. packages/core/ 内无任何 Feed Copilot 业务逻辑（grep `feed_copilot` 返回空）
  5. packages/core/ 内无对 apps/ 的导入（单向依赖验证）
**Plans**: 5 plans
Plans:
- [x] 02-01-PLAN.md — pyproject.toml update, constants, exceptions, schemas
- [x] 02-02-PLAN.md — Utility modules (log, cpu, io, header)
- [x] 02-03-PLAN.md — Config modules and remaining utils (context, gcs)
- [x] 02-04-PLAN.md — HTTP client, LLM Gateway client, package validation
- [x] 02-05-PLAN.md — Gap closure: dataflow.py schema, requests dependency

### Phase 3: packages/agent-framework ADK 框架层
**Goal**: 构建可复用的 ADK 框架层，提取 Agent 组装工厂、泛化 Chat 流程和通用路由，使每个 Sub Agent 只需调用 create_agent() 即可组装自己的 ADK agent
**Depends on**: Phase 2
**Requirements**: FWRK-01, FWRK-02, FWRK-03, FWRK-04, FWRK-05, FWRK-06, FWRK-07, FWRK-08, FWRK-09, FWRK-10, FWRK-11, FWRK-12, FWRK-13, FWRK-14, FWRK-15
**Success Criteria** (what must be TRUE):
  1. `from agent_framework.handlers.agent_factory import create_agent` 导入成功
  2. `create_agent(name="test", model=..., tools=[], instruction_fn=lambda ctx: "test")` 返回有效 LlmAgent
  3. `chat_service.py` 无任何 Feed Copilot 专属逻辑（grep `feed_copilot` 返回空）
  4. packages/agent-framework/ 内无对 apps/ 的导入（单向依赖验证）
  5. `load_agent_prompt("any_agent")` 调用不报错（Langfuse 不可用时回退本地文件）
**Plans**: 3 plans
Plans:
- [x] 03-01-PLAN.md — Framework configs, models, plugin, exception handler (foundation layer)
- [x] 03-02-PLAN.md — Agent factory and generalized services (chat, session, feedback)
- [x] 03-03-PLAN.md — Router factory functions and package exports

### Phase 4: packages/tools-common 通用工具
**Goal**: 提取所有 Sub Agent 可复用的通用工具到 packages/tools-common/，包含 Jailbreak 检测、UI Followup 工具和 RAG 知识库抽象
**Depends on**: Phase 2
**Requirements**: TOOL-01, TOOL-02, TOOL-03, TOOL-04
**Success Criteria** (what must be TRUE):
  1. `from tools_common.general_tools import detect_jailbreak` 导入成功
  2. `from tools_common.ui_tools import display_followup_questions` 导入成功
  3. `from tools_common.knowledge_tools import search_knowledge_base` 导入成功
  4. `detect_jailbreak` 可作为 ADK `before_model_callback` 注册到 LlmAgent
  5. packages/tools-common/ 内无对 apps/ 的导入（单向依赖验证）
**Plans**: 2 plans
Plans:
- [x] 04-01-PLAN.md — Jailbreak detection, followup UI tool, pyproject.toml
- [x] 04-02-PLAN.md — RAG knowledge tools and package exports

### Phase 5: apps/gateway 公共 HTTP 入口
**Goal**: 创建薄层 HTTP Gateway，注册所有 Sub Agent 路由，处理公共中间件和启动初始化，`GET /v1/whoami` 返回 200
**Depends on**: Phase 3
**Requirements**: GW-01, GW-02, GW-03, GW-04, GW-05
**Success Criteria** (what must be TRUE):
  1. `uvicorn apps.gateway.main:app --host 0.0.0.0 --port 9080` 启动无报错
  2. `GET /v1/whoami` 返回 HTTP 200
  3. apps/gateway/main.py 无业务逻辑，仅包含 include_router() 调用
  4. CORS 中间件和请求日志中间件已注册
  5. Gunicorn 配置文件存在且包含 worker 数量计算逻辑
**Plans**: 2 plans
Plans:
- [x] 05-01-PLAN.md — Initialize, middleware, Gunicorn config (foundation modules)
- [x] 05-02-PLAN.md — FastAPI main.py entry point and run_server.sh fix

### Phase 6: apps/feed-copilot Feed Copilot Sub Agent
**Goal**: 使用 packages 能力组装 Feed Copilot Chat Sub Agent，仅保留对话能力（chat、session、feedback），API 路径向后兼容（/feed-copilot/admin/v1/*），在 Gateway 注册
**Depends on**: Phase 3, Phase 4, Phase 5
**Requirements**: FC-01, FC-02, FC-03, FC-04, FC-05, FC-06
**Success Criteria** (what must be TRUE):
  1. `POST /feed-copilot/admin/v1/chat` 携带合法 Headers 返回 AG-UI SSE 流式响应
  2. `GET /feed-copilot/admin/v1/sessions` 返回会话列表（HTTP 200）
  3. `POST /feed-copilot/admin/v1/feedback` 成功接受评分（HTTP 200）
  4. Feed Copilot agent.py 使用 agent_factory.create_agent() 组装，工具仅来自 packages（display_followup_questions、search_knowledge_base）
  5. apps/feed-copilot/ 无对其他 apps/ 子模块的导入（架构约束验证）
**Plans**: 2 plans
Plans:
- [x] 06-01-PLAN.md — Foundation: pyproject.toml, configs, prompt
- [x] 06-04-PLAN.md — Agent assembly, router aggregation, Gateway registration

### Phase 7: 集成测试与 CI
**Goal**: 建立完整测试框架，覆盖 packages 单元测试和 apps 集成测试，配置 CI 工作流，`poetry run pytest tests/` 全部通过
**Depends on**: Phase 6
**Requirements**: TEST-01, TEST-02, TEST-03, TEST-04, TEST-05, TEST-06
**Success Criteria** (what must be TRUE):
  1. `poetry run pytest tests/` 全部通过（至少 15 个测试用例）
  2. `poetry run pytest tests/ --cov=packages --cov-report=term-missing` 覆盖率 ≥ 60%
  3. `.github/workflows/pytest.yml` 存在且在 push 时触发
  4. 测试结构镜像代码结构：tests/packages/ + tests/apps/
**Plans**: 3 plans
Plans:
- [x] 07-01-PLAN.md — Shared fixtures (conftest.py), core unit tests, tools-common unit tests
- [x] 07-02-PLAN.md — Agent-framework unit tests, gateway and feed-copilot integration tests
- [ ] 07-03-PLAN.md — GitHub Actions CI workflow and coverage configuration

### Phase 8: apps/chat Chat Sub Agent 实现
**Goal**: 新增通用 Chat Sub Agent，继承 BaseAgent，在 Gateway 注册路由，`POST /chat/admin/v1/chat` 返回 AG-UI SSE 流式响应
**Depends on**: Phase 3, Phase 4, Phase 5
**Requirements**: CHAT-01, CHAT-02, CHAT-03, CHAT-04, CHAT-05
**Success Criteria** (what must be TRUE):
  1. apps/chat/ 目录结构完整，`poetry install` 后 `from chat.agent import ChatAgent` 导入成功
  2. `ChatAgent().get_instruction()` 返回非空字符串通用对话指令
  3. `ChatAgent().tools` 包含 `display_followup_questions` 工具
  4. `POST /chat/admin/v1/chat` 携带合法 Headers 返回 AG-UI SSE 流式响应（HTTP 200，Content-Type: text/event-stream）
  5. apps/chat/ 无对其他 apps/ 子模块的导入（架构约束验证）
**Plans**: 2 plans
Plans:
- [ ] 08-01-PLAN.md — Chat Sub Agent package: ChatAgent class, configs, router aggregation
- [ ] 08-02-PLAN.md — Gateway registration, workspace config, architecture validation

### Phase 9: Chat Sub Agent 单元测试
**Goal**: 为 ChatAgent 组装逻辑与路由注册编写单元测试，保证 Chat Sub Agent 的结构正确性可通过自动化验证
**Depends on**: Phase 8
**Requirements**: CHAT-06
**Success Criteria** (what must be TRUE):
  1. `tests/apps/test_chat.py` 存在，`poetry run pytest tests/apps/test_chat.py` 全部通过
  2. ChatAgent 继承关系验证：`issubclass(ChatAgent, BaseAgent)` 为 True
  3. 路由注册测试：Gateway TestClient 对 `/chat/admin/v1/` 路径的请求返回可预期的状态码（非 404）
**Plans**: TBD

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Monorepo 脚手架与开发工具链 | 3/3 | Complete | 2026-03-26 |
| 2. packages/core 共享基础设施 | 5/5 | Complete   | 2026-03-26 |
| 3. packages/agent-framework ADK 框架层 | 3/3 | Complete   | 2026-03-26 |
| 4. packages/tools-common 通用工具 | 2/2 | Complete   | 2026-03-26 |
| 5. apps/gateway 公共 HTTP 入口 | 2/2 | Complete   | 2026-03-26 |
| 6. apps/feed-copilot Feed Copilot Sub Agent | 2/2 | Complete   | 2026-03-26 |
| 7. 集成测试与 CI | 2/3 | In Progress|  |
| 8. apps/chat Chat Sub Agent 实现 | 0/2 | Planned | - |
| 9. Chat Sub Agent 单元测试 | 0/TBD | Not started | - |
