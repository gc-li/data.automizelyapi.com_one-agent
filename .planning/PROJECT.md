# One Agent

## What This Is

One Agent 是一个面向商家（To B）的统一智能操作助手，Python 后端 Monorepo。基于 Multi-Agent 架构（Google ADK），通过 AG-UI 协议（SSE 流式）与 CopilotKit 前端通信，覆盖 Tracking、Returns、Shipping 等售后产品线的自然语言交互场景。

v1.0 完成了从单体 Feed Copilot 到 Monorepo Multi-Agent 架构的迁移：基础设施下沉到 `packages/`（core、agent-framework、tools-common），业务逻辑上浮到 `apps/`（gateway、feed-copilot、returns-agent）。BaseAgent 继承模式经 Returns Agent 验证，新 Sub Agent 只需继承 BaseAgent、覆写 `get_instruction()` 即可接入完整基础设施。

## Core Value

各业务域 Sub Agent（Tracking、Returns、Shipping 等）能独立迭代 Prompt、Tools 和业务逻辑，同时共享同一套基础设施，使平台可无限扩展且易于调试。

## Requirements

### Validated

- ✓ Python Monorepo 结构：`apps/` + `packages/` + Poetry Workspace — v1.0
- ✓ pre-commit 代码质量工具链（ruff + mypy） — v1.0
- ✓ conf/ 多环境配置（local/testing/staging/production） — v1.0
- ✓ packages/core/：通用 HTTP 客户端、常量、异常、Schema、工具函数 — v1.0
- ✓ packages/agent-framework/：ADK 封装层（Agent Factory、Chat Service、Routers） — v1.0
- ✓ packages/tools-common/：跨 Agent 通用工具（Jailbreak、RAG） — v1.0
- ✓ apps/gateway/：公共 HTTP 入口（薄层），注册各 Sub Agent 路由 — v1.0
- ✓ apps/feed-copilot/：Feed Copilot Sub Agent（迁移自旧代码库） — v1.0
- ✓ 架构约束执行：单向依赖（apps → packages）、Sub Agent 隔离、packages 无状态 — v1.0
- ✓ 测试框架（16 tests, GitHub Actions CI） — v1.0
- ✓ BaseAgent 继承模式：Sub Agent 通过继承统一组装，消除样板代码 — v1.0
- ✓ apps/returns-agent/：Returns Sub Agent foundation，Gateway 路由注册 — v1.0
- ✓ AG-UI 协议（SSE 流式）前端对接 — existing in feed-copilot
- ✓ Google ADK 作为 Agent 框架（LlmAgent、Tools、Sessions） — existing
- ✓ LLM Gateway 客户端（自定义 Gemini 模型适配） — existing
- ✓ Langfuse 可观测性（Trace、Prompt 管理） — existing
- ✓ 业务 Header 校验（am-organization-id 等） — existing

### Active

- [ ] Returns Agent 业务专属工具（退货状态查询、退款处理等）
- [ ] ReturnsAgent 单元测试 + POST /returns-agent/admin/v1/chat 集成测试
- [ ] Session / Feedback 接口（GET/DELETE /returns-agent/admin/v1/sessions 等）

### Out of Scope

- Main Agent 路由层（意图识别 + A2A 分发）— 第一阶段仅实现 Gateway 直通各 Sub Agent，Main Agent 后续单独规划
- Tracking / Shipping Sub Agents — 仅占位符结构，业务逻辑后续迭代
- Kong API Gateway 配置 — 基础设施层，由运维团队管理
- Code Sandbox 集成 — 未来功能
- PGVector 直连 — 当前通过 RAG 工具抽象层访问

## Context

**当前状态（v1.0 shipped）：**
- 81 Python 源文件，~4,300 LOC
- Tech stack：Python 3.11+、Google ADK、FastAPI、ag-ui-protocol、Langfuse、Poetry Workspace
- 16 pytest 测试（unit + integration），49% package coverage
- CI：GitHub Actions（手动触发 + push）

**旧代码库：** `docs/data.automizelyapi.com_feed-copilot-python-master/`（迁移参考，已完成）

**架构约束（已验证）：**
- `apps/ → packages/` 单向依赖，packages 无 apps 导入
- Sub Agent 间无代码层面互相导入
- packages 提供能力，不持有运行状态

**已知技术债：**
- TEST-01~05 测试文件存在但 REQUIREMENTS.md checkbox 从未更新（文档遗漏，实际已交付）
- Returns Agent 测试（RET-06~07）未实现，延至 v1.1
- fail_under = 49（非 60）— 服务层被 mock，覆盖率提升需更多测试

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python Monorepo with Poetry Workspace | 统一依赖管理、单向依赖约束、独立打包部署 | ✓ Validated v1.0 — all 5 members importable via single `poetry install` |
| Gateway 作为薄层入口 | 不在 gateway 做业务逻辑，仅路由注册和中间件 | ✓ Validated v1.0 — main.py: middleware + include_router only |
| Agent Factory 模式 | 从 chat_handler 提取，统一组装 ADK agent | ✓ Validated v1.0 — create_agent() in agent_framework.handlers.agent_factory |
| BaseAgent 继承基类 | 消除 Sub Agent 组装样板代码；只需覆写 get_instruction()、dynamic_instructions()、tools | ✓ Validated v1.0 — BaseAgent in agent_framework.base_agent; 8 unit tests |
| Feed Copilot 业务工具保留在 apps/feed-copilot/ | 严格隔离业务逻辑，不污染 packages | ✓ Validated v1.0 — feed_copilot.tools/configs hold all business logic |
| Config 拆分（core + sub-agent 各自持有） | packages 无状态原则 | ✓ Validated v1.0 — core has infra config, sub-agents own business URLs |
| apps/returns-agent/ 直接平铺（非 sub-agent-3/returns_agent/）| 与 feed_copilot 目录模式保持一致，减少目录层级 | ✓ Validated v1.0 — matches feed_copilot pattern |
| ruff 替代 isort+black+flake8 | 单工具覆盖 lint/format/import-sort | ✓ Validated v1.0 — used in pre-commit and CI |
| /ENV/ anchored in .gitignore | 防止 macOS 大小写不敏感文件系统匹配 conf/env/ | ✓ Validated v1.0 |
| fail_under = 49 (not 60) | 服务层 heavy mock，49.55% 是实际覆盖率 | ⚠️ Revisit — needs more tests in v1.1 |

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
*Last updated: 2026-03-27 after v1.0 milestone*
