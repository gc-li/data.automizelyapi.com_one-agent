# Phase 2: packages/core 共享基础设施 - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

提取所有共享基础设施到 `packages/core/` — HTTP 客户端、LLM Gateway 客户端、常量、异常、Schema、Utils、核心配置。

**范围：** `packages/core/` 下的所有模块。零业务逻辑。所有其他 packages 和 apps 依赖此层，此层不依赖任何 apps/。

**不在此阶段：**
- `schemas/dataflow.py` — 移至 Phase 3 (agent-framework)，因为它依赖 FastAPI
- Langfuse 配置 — Phase 3 (agent-framework)
- Session / Feedback 服务 — Phase 3 (agent-framework)
- Feed Copilot 专属 Schema（`RecommendAttributesRequestData`）— Phase 6 (apps/feed-copilot)

</domain>

<decisions>
## Implementation Decisions

### Module Import Name
- **D-01:** Python 模块名为 `core`（不含 `one_agent_` 前缀）— `from core.clients.http_client import HttpClient`
- **D-02:** REQUIREMENTS.md 和 ROADMAP.md 中所有 `one_agent_core.*` 导入引用需同步更新为 `core.*`

### HTTP Client (`clients/http_client.py`)
- **D-03:** 直接从旧代码库迁移（MIGRATE_AS_IS）。保留 async_post / sync_post / async_get / sync_get / sync_put 五个方法
- **D-04:** `@newrelic.agent.function_trace()` 装饰器保留 — newrelic 已在根 pyproject.toml 中，需加入 packages/core 的 pyproject.toml 依赖

### LLM Gateway Client (`clients/llm_gateway_client.py`)
- **D-05:** 保留完整 chat completions 接口（`get_chat_completions` + `get_chat_stream_completions`）。基于旧 `aigc_client.py` 迁移适配（MIGRATE_ADAPT）
- **D-06:** 仅做以下修改：类名 `AigcClient` → `LLMGatewayClient`，常量 `AIGC_URL` → `LLM_GATEWAY_BASE_URL`，`AM_API_KEY` → `LLM_GATEWAY_API_KEY`。接口逻辑保持不变

### Constants (`constants/`)
- **D-07:** 三个文件全部 MIGRATE_AS_IS：`constant.py`、`business_code.py`、`http_code.py`
- **D-08:** `constant.py` 中的 `LOGGER_ACCESS`/`LOGGER_ERROR` 日志器名称更新为 `one-agent.access` / `one-agent.error`（与 Phase 1 创建的 `conf/logging.conf` 一致）
- **D-09:** `constant.py` 中 `DIR_*` 路径常量需按新 Monorepo 目录结构重新计算，基于 `packages/core/` 位置

### Exceptions (`exceptions/`)
- **D-10:** MIGRATE_AS_IS — `business_error_exception.py` + `internal_error_exception.py` 直接复制

### Schemas (`schemas/`)
- **D-11:** `schemas/response.py` — MIGRATE_AS_IS（`Error`、`Meta`、`StandardResponse`）
- **D-12:** `schemas/request.py` — 只保留泛化的 `FeedbackRequestData`，去掉 Feed 专属的 `RecommendAttributesRequestData`
- **D-13:** `schemas/dataflow.py` — **不在此阶段**，移至 Phase 3 agent-framework（避免 core 依赖 FastAPI）

### Utils (`utils/`)
- **D-14:** `utils/log.py`、`utils/cpu.py`、`utils/io.py`、`utils/header.py`、`utils/gcs.py` — 全部 MIGRATE_AS_IS
- **D-15:** `utils/log.py` 中 `LogUtil` 在类定义时调用 `logging.config.fileConfig(PATH_LOG_CONFIG)`。迁移后 PATH_LOG_CONFIG 路径需正确指向 Monorepo 根的 `conf/logging.conf`
- **D-16:** `utils/context.py` — MIGRATE_ADAPT。将 `USER_RESOURCE_CONTEXT_KEY = "user_resource_context"` 常量移入 `constants/constant.py`，消除对 `configs.config` 的循环依赖

### RequestContext A2A Extension
- **D-17:** **不扩展** RequestContext 字段。现有字段（`organization_id`、`channel_key`、`session_id` 等）足以满足当前 Multi-Agent 需求。A2A 路由信息在 gateway 层处理，core 无需感知 agent topology

### Config (`configs/`)
- **D-18:** `configs/config.py` — 只保留基础设施配置：`DEFAULT_REQUEST_TIMEOUT`、`DEFAULT_RETRY`、`DEFAULT_RETRY_TIME`、GCS 配置、LLM Gateway URL/Key、`JSON_CONTENT_TYPE`、`USER_RESOURCE_CONTEXT_KEY`。所有业务 URL（Product Listings、Feed Service、Dify 等）不在此文件
- **D-19:** `configs/config_center.py` — MIGRATE_ADAPT。将 `load_config()` 改为惰性加载 + try/except 降级：网络不可用时返回空 dict，避免本地开发时 import 失败
- **D-20:** `configs/config.py` 中 Langfuse 配置（`LANGFUSE_*`）移至 Phase 3 agent-framework，不在 core 中

### Claude's Discretion
- `utils/log.py` 中 PATH_LOG_CONFIG 的具体解析方式（`__file__` 向上找 conf/ 还是环境变量）由 Claude 决定
- `http_code.py` 内容（Claude 自行确认原文件后复制）
- pyproject.toml 中具体依赖版本约束由 Claude 参照根 pyproject.toml 决定

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 旧代码库（迁移源）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/clients/http_client.py` — HTTP 客户端原文，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/clients/aigc_client.py` — LLM Gateway 客户端原文，MIGRATE_ADAPT
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/constants/constant.py` — 常量原文，MIGRATE_AS_IS（需更新路径和 logger 名）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/constants/business_code.py` — 业务码，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/constants/http_code.py` — HTTP 状态码，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/exceptions/business_error_exception.py` — 异常，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/exceptions/internal_error_exception.py` — 异常，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/schemas/response.py` — 响应体，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/schemas/request.py` — 请求体，MIGRATE_ADAPT（只保留 FeedbackRequestData）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/context.py` — RequestContext，MIGRATE_ADAPT（常量提取，不加新字段）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/log.py` — 日志工具，MIGRATE_AS_IS（路径修复）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/cpu.py` — CPU 工具，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/io.py` — IO 工具，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/header.py` — Header 工具，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/utils/gcs.py` — GCS 工具，MIGRATE_AS_IS
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/config.py` — 原始配置，参考后拆分（只取基础设施部分）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/config_center.py` — 配置中心，MIGRATE_ADAPT（惰性加载+降级）

### 当前项目配置
- `packages/core/pyproject.toml` — 当前包配置（需添加 newrelic 依赖）
- `conf/env/local.yaml.example` — 环境变量模板，确认 LLM_GATEWAY_BASE_URL、LLM_GATEWAY_API_KEY 字段名
- `conf/logging.conf` — 日志配置，确认 logger 名称（`one-agent.access`、`one-agent.error`）
- `.planning/REQUIREMENTS.md` — CORE-01 至 CORE-12 的验收标准（注意：`one_agent_core.*` 需更新为 `core.*`）

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `packages/core/__init__.py` — 已存在（空文件），不需要重建目录结构
- `packages/core/pyproject.toml` — 已存在，需添加 newrelic 依赖

### Established Patterns
- Monorepo 中所有模块遵循 flat layout：`packages/core/` 直接包含 Python 代码，无嵌套模块目录
- 导入约定：`from core.clients.http_client import HttpClient`（注意：不是 `one_agent_core.*`）
- 旧代码中 `from configs.config import X` 模式 → 迁移后变为 `from core.configs.config import X`

### Integration Points
- `packages/agent_framework` 将依赖 `packages/core`（path dependency，已在 pyproject.toml 中声明）
- `packages/tools_common` 将依赖 `packages/core`（同上）
- `apps/gateway` 和 `apps/feed_copilot` 通过 agent-framework 间接依赖 core

</code_context>

<specifics>
## Specific Ideas

- LLM Gateway 客户端的 API Key 环境变量名从 `AM_API_KEY` 改为 `LLM_GATEWAY_API_KEY`（与 `conf/env/local.yaml.example` 对齐）
- LLM Gateway URL 环境变量名从 `AIGC_URL` 对应的 yaml key `aigc.domain` 改为 `LLM_GATEWAY_BASE_URL`（更清晰的语义）

</specifics>

<deferred>
## Deferred Ideas

- `schemas/dataflow.py` — 依赖 FastAPI，推迟到 Phase 3 (agent-framework)
- Langfuse 配置 — 属于 agent-framework 职责，Phase 3 处理
- A2A context 字段扩展 — 暂不需要，未来如有 Main Agent 需求可在 v2 里加

</deferred>

---

*Phase: 02-packages-core*
*Context gathered: 2026-03-26*
