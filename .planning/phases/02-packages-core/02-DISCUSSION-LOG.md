# Phase 2: packages/core 共享基础设施 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-26
**Phase:** 02-packages-core
**Areas discussed:** A2A Context Fields, LLM Gateway Client Interface

---

## A2A Context Fields

| Option | Description | Selected |
|--------|-------------|----------|
| 不扩展（现有字段够用） | 现有字段已覆盖 org/channel/user/session — A2A 路由信息在 gateway 层处理，core 无需感知 agent topology | ✓ |
| 加 agent_name 字段 | 标识当前处理请求的 sub-agent 名称（如 feed_copilot），用于 Langfuse trace 关联和日志追踪 | |
| 加 A2A 完整字段组 | agent_name + parent_agent_id + invocation_id，支持 Google ADK A2A 协议完整追踪链路 | |

**User's choice:** 不扩展（现有字段够用）
**Notes:** 推荐选项。现阶段无 Main Agent，gateway 直通 feed-copilot，不需要 agent topology 感知。

---

## LLM Gateway Client Interface

| Option | Description | Selected |
|--------|-------------|----------|
| 完整 chat completions（保留接口） | 保留 get_chat_completions() + get_chat_stream_completions()，仅重命名 + 更新 URL/key 常量。RAG 工具直接调用，零改动 | ✓ |
| 薄层 HTTP 封装 | 只暴露 post(url, headers, payload)，不解析 OpenAI schema。调用方（tools-common）自己解析响应。更通用但调用方代码更多 | |

**User's choice:** 完整 chat completions（保留接口）
**Notes:** 推荐选项。aigc_client 接口已经稳定，RAG 工具依赖它，保留避免下游改动。

---

## Claude's Discretion

- `utils/log.py` PATH_LOG_CONFIG 解析方式
- `http_code.py` 内容确认
- pyproject.toml 依赖版本约束

## Deferred Ideas

- schemas/dataflow.py → Phase 3 (agent-framework)，避免 FastAPI 依赖进入 core
- Langfuse 配置 → Phase 3 (agent-framework)
- A2A context 字段扩展 → v2，当 Main Agent 有实际需求时再加
