# One Agent

## What This Is

One Agent 是一个面向商家（To B）的统一智能操作助手，Python 后端 Monorepo。基于 Multi-Agent 架构（Google ADK），通过 AG-UI 协议（SSE 流式）与 CopilotKit 前端通信，覆盖 Tracking、Returns、Shipping 等售后产品线的自然语言交互场景。本项目从单体 Feed Copilot 架构重构而来，将基础设施下沉到 `packages/`，业务逻辑上浮到 `apps/`，实现各 Sub Agent 独立迭代。

## Current Milestone: v1.1 Returns Sub Agent Chat

**Goal:** 在 apps/ 中实现 sub-agent-3（Returns Agent），继承 BaseAgent，提供 Chat SSE 流式接口，并在 Gateway 注册路由

**Target features:**
- apps/sub-agent-3/ 目录结构（Poetry workspace 成员）
- ReturnsAgent 继承 BaseAgent，覆写 get_instruction() / tools
- POST /returns/admin/v1/chat — AG-UI SSE 流式响应
- 在 Gateway 注册 returns 路由
- 通用工具集成（Jailbreak 检测、RAG 知识库 from tools-common）
- 测试覆盖

## Core Value

各业务域 Sub Agent（Tracking、Returns、Shipping 等）能独立迭代 Prompt、Tools 和业务逻辑，同时共享同一套基础设施，使平台可无限扩展且易于调试。

## Requirements

### Validated

- ✓ AG-UI 协议（SSE 流式）前端对接 — existing in feed-copilot
- ✓ Google ADK 作为 Agent 框架（LlmAgent、Tools、Sessions）— existing
- ✓ LLM Gateway 客户端（自定义 Gemini 模型适配）— existing
- ✓ Langfuse 可观测性（Trace、Prompt 管理）— existing
- ✓ HTTP Session Service 对接 — existing
- ✓ 业务 Header 校验（am-organization-id 等）— existing
- ✓ Jailbreak Detection — existing
- ✓ 知识库 RAG 工具 — existing
- ✓ 统一错误处理与响应格式 — existing
- ✓ Gunicorn + FastAPI 服务部署 — existing

### Active

- ✓ Python Monorepo 结构：`apps/` + `packages/` + Poetry Workspace — Validated in Phase 01: monorepo
- ✓ pre-commit 代码质量工具链（ruff + mypy + pre-commit-hooks）— Validated in Phase 01: monorepo
- ✓ conf/ 多环境配置（local/testing/staging/production）— Validated in Phase 01: monorepo
- ✓ packages/core/：通用 HTTP 客户端、常量、异常、Schema、工具函数 — Validated in Phase 02: packages-core
- ✓ packages/agent-framework/：ADK 封装层（Agent Factory、Chat Service、Routers）— Validated in Phase 03: packages-agent-framework-adk
- ✓ packages/tools-common/：跨 Agent 通用工具（Jailbreak、RAG）— Validated in Phase 04: packages-tools-common
- ✓ apps/gateway/：公共 HTTP 入口（薄层），注册各 Sub Agent 路由 — Validated in Phase 05: apps-gateway-http
- ✓ apps/feed-copilot/：Feed Copilot Sub Agent（迁移自旧代码库业务逻辑）— Validated in Phase 06: apps-feed-copilot
- ✓ 架构约束执行：单向依赖（apps → packages）、Sub Agent 隔离、packages 无状态 — Validated in Phase 06
- ✓ 测试框架（镜像 apps/ + packages/ 结构）— Validated in Phase 07: ci
- ✓ Sub Agent 继承基类（BaseAgent）统一组装模式 — Validated quick-260327-fir: 各 Sub Agent 继承 `agent_framework.base_agent.BaseAgent`，通过 `build()` 统一组装，覆写 `get_instruction()` / `dynamic_instructions()` / `tools`
- ✓ apps/sub-agent-3/（Returns Agent）作为 Poetry workspace 成员，ReturnsAgent 继承 BaseAgent — Validated in Phase 08: apps-sub-agent-3-returns-agent

### Out of Scope

- Main Agent 路由层（意图识别 + A2A 分发）— 第一阶段仅实现 Gateway 直通 feed-copilot，Main Agent 后续单独规划
- Returns Agent 业务专属工具（退货状态查询等）— chat 接口先行，业务工具后续迭代
- Tracking / Shipping Sub Agents — 仅占位符结构，业务逻辑后续迭代
- Code Sandbox 集成 — 未来功能
- PGVector 直接集成 — 当前通过 RAG 工具抽象层访问，不直连

## Context

**技术背景**：旧代码库 `data.automizelyapi.com_feed-copilot-python-master` 为单体 FastAPI + ADK 应用，所有工具（40+ 个）注册在单个 `root_agent` 上，业务逻辑与基础设施耦合在 `app/` 目录下。迁移目标是将其重构为 Monorepo，使 Feed Copilot 成为第一个 Sub Agent。

**可迁移模块**（来自旧代码库分析）：
- MIGRATE_AS_IS：http_client、constants/、exceptions/、schemas/response.py、utils/（log/cpu/io/header/gcs）、models/custom_gemini.py、configs/gunicorn.py
- MIGRATE_ADAPT：aigc_client→llm_gateway_client、utils/context.py（扩展 A2A 上下文）、handlers/exception_handler.py、services/（session/feedback）、routers/（session/feedback/whoami→health）、schemas/（request/dataflow）、configs/langfuse.py、plugins/llm_cost_headers_plugin.py
- MIGRATE_REFACTOR：handlers/chat_handler.py→agent_factory、services/chat_service.py（泛化 AG-UI 桥接）、configs/config.py（拆分 core vs sub-agent）、configs/prompt_loader.py（泛化）、tools/general_tools.py（拆分）、tools/knowledge_tools.py（RAG 抽象）
- Feed 业务工具保留在 apps/feed-copilot/tools/（product_listing、products_center、feed_events、plan 等）

**关键依赖**：Python >= 3.11、Poetry >= 1.8、google-adk、FastAPI、ag-ui-protocol、langfuse

## Constraints

- **Tech Stack**: Python + Google ADK + FastAPI — 由现有团队技术栈决定，不引入新框架
- **Dependency Direction**: apps 可依赖 packages，packages 不得依赖 apps — 架构约束
- **Sub Agent Isolation**: 各 apps/sub-agent-* 严禁代码层面互相导入 — 架构约束
- **Packages Stateless**: packages 提供能力，不持有运行状态 — 架构约束
- **Backward Compatibility**: Feed Copilot API 路径（/feed-copilot/admin/v1/*）保持不变，避免前端改动

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python Monorepo with Poetry Workspace | 统一依赖管理、单向依赖约束、独立打包部署 | ✓ Validated Phase 01 — Poetry workspace works, all 5 members importable |
| Gateway 作为薄层入口 | 不在 gateway 做业务逻辑，仅路由注册和中间件 | ✓ Validated Phase 05 — main.py contains only middleware + include_router, /v1/whoami returns 200 |
| Agent Factory 模式 | 从 chat_handler 提取，让每个 Sub Agent 用统一方式组装 ADK agent | ✓ Validated Phase 03 — create_agent() factory in agent_framework.handlers.agent_factory |
| BaseAgent 继承基类 | Sub Agent 通过继承 BaseAgent 消除组装样板代码（URL 构建、CustomGemini 创建、create_agent/create_adk_agent 调用）；只需覆写 get_instruction()、dynamic_instructions()、tools | ✓ Validated quick-260327-fir — BaseAgent in agent_framework.base_agent; FeedCopilotAgent subclasses it; 8 unit tests |
| Feed Copilot 业务工具下沉到 apps/feed-copilot/ | 严格隔离业务逻辑，不污染 packages | ✓ Validated Phase 06 — feed_copilot.tools/configs hold business logic |
| Config 拆分（core + sub-agent 各自持有） | packages 无状态原则，Sub Agent 自己管理业务 URL 配置 | ✓ Validated Phase 06 — feed_copilot.configs.config holds Dify/business URLs |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-03-27 — Phase 08 complete (Returns Agent workspace scaffold + ReturnsAgent class)*
