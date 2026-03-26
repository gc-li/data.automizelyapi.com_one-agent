# Phase 7: 集成测试与 CI - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-26
**Phase:** 07-集成测试与 CI
**Mode:** --auto (user pre-answered all gray areas)
**Areas discussed:** Mock 策略, Coverage 范围, CI trigger, 集成测试深度

---

## Mock 策略

| Option | Description | Selected |
|--------|-------------|----------|
| 将原代码中的配置复制过来 | 从旧代码库复制 env var 配置值，对外部调用点用 patch | ✓ |
| 完全 mock 所有外部依赖 | pytest-mock stub 掉所有外部服务 | |
| 使用 pytest-httpx 拦截 HTTP | HTTP 层 mock | |

**User's choice:** 将原代码中的配置复制过来
**Notes:** 配置值从 `docs/data.automizelyapi.com_feed-copilot-python-master/` 复制；外部服务调用点用 `unittest.mock.patch`

---

## Coverage 范围

| Option | Description | Selected |
|--------|-------------|----------|
| 60% 目标，packages/ 范围 | --cov=packages，排除 configs/、__init__.py | ✓ |
| 60% 目标，全量覆盖 | --cov=packages --cov=apps | |
| 无覆盖率目标 | 只跑测试，不统计覆盖率 | |

**User's choice:** 60% 目标的模块范围和排除项
**Notes:** 覆盖率统计 packages/ only；排除 configs/、__init__.py、langfuse.py

---

## CI Trigger

| Option | Description | Selected |
|--------|-------------|----------|
| workflow_dispatch only（暂时不跑） | 手动触发，不自动跑 | ✓ |
| push to main/master | 每次 push 自动触发 | |
| PR + push | PR 和 push 都触发 | |

**User's choice:** 暂时不跑
**Notes:** 创建 .github/workflows/pytest.yml 但 trigger 设为 workflow_dispatch

---

## 集成测试深度

| Option | Description | Selected |
|--------|-------------|----------|
| packages 测工具类功能 + apps 测 HTTP Chat | 功能验证 + 端到端 HTTP | ✓ |
| packages 仅测导入 + apps 仅测路由注册 | 浅层验证 | |
| 纯单元测试（全部 mock） | 无集成 | |

**User's choice:** packages 测试工具类的功能，apps 测试正式的 HTTP Chat
**Notes:** packages: context.py、schemas、exceptions、general_tools、ui_tools、knowledge_tools；apps: POST /feed-copilot/admin/v1/chat

---

## Claude's Discretion

- 具体 mock patch 路径由执行 agent 根据代码确定
- conftest.py fixture scope 由执行 agent 判断
- PYTHONPATH 环境变量设置方式由执行 agent 决定

## Deferred Ideas

- 自动 CI trigger（push to main）— 后续升级
- apps/ coverage 统计 — v2 阶段
