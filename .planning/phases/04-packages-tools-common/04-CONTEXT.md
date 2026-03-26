# Phase 4: packages/tools-common 通用工具 - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

将旧代码库 `app/tools/general_tools.py` 和 `app/tools/knowledge_tools.py` 拆分并泛化为 `packages/tools_common/` 下的三个模块：`general_tools.py`（Jailbreak 检测）、`ui_tools.py`（Followup UI）、`knowledge_tools.py`（RAG 检索）。

**范围：** `packages/tools_common/` 下的所有模块（TOOL-01 ~ TOOL-04）。

**不在此阶段：**
- `apps/feed-copilot/` — Feed Copilot 调用这些工具的方式（Phase 6）
- `apps/gateway/` — HTTP 入口（Phase 5）
- 其他 Sub Agent 的 RAG 配置（后续迭代）

</domain>

<decisions>
## Implementation Decisions

### Jailbreak Detector API (TOOL-01)

- **D-01:** `detect_jailbreak` 直接导出为 ADK `before_model_callback` 兼容函数，使用通用拒绝消息（不含 Feed Copilot 品牌名），满足 `from tools_common.general_tools import detect_jailbreak` 导入和 SC-4 直接注册需求
- **D-02:** 同时提供工厂函数 `create_jailbreak_detector(agent_name: str) -> Callable[[CallbackContext, LlmRequest], Optional[LlmResponse]]`，Sub Agent 需自定义拒绝消息时使用。ADK callback 固定签名限制通过工厂闭包解决
- **D-03:** 通用拒绝消息模板：`"Sorry, I am a virtual assistant and my purpose is to help you with [agent_name]. What else can I help you with today?"` — `detect_jailbreak` 使用 `"your assistant"` 作为默认 agent_name

[auto] Jailbreak API — Q: "How to pass agent_name to ADK callback with fixed signature?" → Selected: "Factory function create_jailbreak_detector(agent_name)" (recommended default)

### LLM Client for Jailbreak (TOOL-01)

- **D-04:** 使用 `LLMGatewayClient` from `core.clients.llm_gateway_client`（替换旧 `AigcClient`，对齐 Phase 2 D-05/D-06）
- **D-05:** 使用 `MODEL_GPT_4_1` from `core.constants.constant`（旧代码已使用此常量，Phase 2 MIGRATE_AS_IS）
- **D-06:** `ResponsibleAIPolicyViolation` 异常捕获逻辑保持不变（旧代码已有，MIGRATE_AS_IS）

[auto] LLM Client — Q: "Which client for jailbreak detection?" → Selected: "LLMGatewayClient from core directly with MODEL_GPT_4_1" (recommended default)

### RAG 知识库工具 Config 注入 (TOOL-03)

- **D-07:** `search_knowledge_base` 导出为工厂函数：`search_knowledge_base(workflow_url: str, workflow_key: str, am_api_key: str) -> Callable[[str], str]`
  - 返回的闭包签名为 `(query: str) -> str`，ADK 解析此签名生成 Tool Schema（config 参数不污染 schema）
  - 闭包内部的 docstring 是 ADK 工具描述（需完整保留旧代码 `search_help_articles` 的 docstring 并泛化措辞）
- **D-08:** Feed Copilot（Phase 6）调用方式：`rag_tool = search_knowledge_base(workflow_url=config.DIFY_WORKFLOW_URL, workflow_key=config.DIFY_RAG_WORKFLOW_KEY, am_api_key=config.AM_API_KEY)`
- **D-09:** 函数名从 `search_help_articles` 重命名为 `search_knowledge_base`（对齐 REQUIREMENTS SC-3）

[auto] RAG Injection — Q: "How to pass Sub Agent-specific Dify config without polluting ADK tool schema?" → Selected: "Factory pattern — search_knowledge_base(url, key, am_api_key) returns (query) -> str closure" (recommended default)

### File Split (TOOL-01, TOOL-02)

- **D-10:** 旧 `general_tools.py` 拆分为两个文件：
  - `general_tools.py` — `detect_jailbreak` + `create_jailbreak_detector`（ADK callback 相关）
  - `ui_tools.py` — `display_followup_questions`（ADK Tool，UI 渲染）
- **D-11:** `display_followup_questions` MIGRATE_AS_IS——函数逻辑、docstring、参数全部保留，仅更新导入路径（无 core 依赖，`ToolContext` 来自 `google.adk.tools.tool_context`）

[auto] File split — Q: "How to split general_tools?" → Selected: "REQUIREMENTS-decided: general_tools.py=detect_jailbreak, ui_tools.py=display_followup_questions" (requirements-locked)

### Dependency Constraints (TOOL-04)

- **D-12:** `packages/tools_common/` 仅依赖 `packages/core`（one-agent-core），不依赖 `packages/agent_framework`（单向依赖约束）
- **D-13:** `knowledge_tools.py` 导入：`from core.clients.http_client import HttpClient`，`from core.constants.constant import ...`
- **D-14:** `general_tools.py` 导入：`from core.clients.llm_gateway_client import LLMGatewayClient`，`from core.constants.constant import KEY_CONTENT, KEY_MODEL, KEY_ROLE, MODEL_GPT_4_1, ROLE_SYSTEM, ROLE_USER`
- **D-15:** `utils/context.py` 的 `get_user_id` — 检查 core 中是否存在此函数；若不存在，knowledge_tools 需从 `core.utils.context import get_request_context` 然后自行提取 user_id

### Claude's Discretion

- `create_jailbreak_detector` 是否也放在 `general_tools.py` 的 `__init__.py` 公开导出，由 Claude 决定（保持模块一致性）
- `search_knowledge_base` 内部闭包函数的命名（`_search_impl` 或 `search` 等）由 Claude 决定
- `tools_common/__init__.py` 公开导出的具体条目，由 Claude 参照 Phase 3 `agent_framework/__init__.py` 模式决定

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 旧代码库（迁移源）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/tools/general_tools.py` — Jailbreak Detection + Followup UI 原文（MIGRATE_REFACTOR：拆分 + 去品牌化 + 替换 AigcClient）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/tools/knowledge_tools.py` — RAG 检索原文（MIGRATE_REFACTOR：工厂模式 + 重命名 + 泛化 config）

### 当前项目依赖
- `packages/core/clients/llm_gateway_client.py` — LLMGatewayClient（替换 AigcClient）
- `packages/core/clients/http_client.py` — HttpClient（knowledge_tools 使用）
- `packages/core/constants/constant.py` — MODEL_GPT_4_1、KEY_* 常量
- `packages/core/configs/config.py` — LLM_GATEWAY_BASE_URL、LLM_GATEWAY_API_KEY
- `packages/core/utils/context.py` — get_request_context（确认 get_user_id 是否存在）
- `packages/tools_common/pyproject.toml` — 包配置（已存在，依赖 one-agent-core）

### 需求文档
- `.planning/REQUIREMENTS.md` — TOOL-01 ~ TOOL-04 验收标准（包含 SC 导入路径和函数名）

### 无外部 specs — requirements 已完整捕获在上方 decisions 中

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `packages/tools_common/__init__.py` — 已存在（空），无需重建
- `packages/tools_common/pyproject.toml` — 已存在，依赖 `one-agent-core` 已声明
- `packages/core/clients/llm_gateway_client.py` — `LLMGatewayClient.get_chat_completions()` 接口已就绪
- `packages/core/constants/constant.py` — `MODEL_GPT_4_1`、`KEY_CONTENT`、`KEY_MODEL`、`KEY_ROLE`、`ROLE_SYSTEM`、`ROLE_USER` 均已 MIGRATE_AS_IS

### Established Patterns (from Phase 2-3)
- 模块名下划线：`tools_common`（对应 `packages/tools_common/`）
- Flat layout：模块直接在 `packages/tools_common/` 下
- 惰性加载 + try/except 降级（若 ADK 初始化失败时用）
- MIGRATE_AS_IS 优先：只改导入路径，不改逻辑

### Integration Points
- `apps/feed-copilot/agent.py`（Phase 6）将 import `from tools_common.general_tools import detect_jailbreak`
- `apps/feed-copilot/agent.py`（Phase 6）将 import `from tools_common.ui_tools import display_followup_questions`
- `apps/feed-copilot/agent.py`（Phase 6）将 import `from tools_common.knowledge_tools import search_knowledge_base`，然后调用工厂函数得到具体工具

</code_context>

<specifics>
## Specific Ideas

- `search_knowledge_base` 工厂模式关键点：内部闭包的 docstring 必须完整（ADK 从中生成 Tool 描述），包含 Args、Returns 和使用说明
- `detect_jailbreak` 的通用拒绝消息去掉 "Feed Copilot" 和 "AfterShip" 等品牌名，改为通用措辞
- Phase 6 中 Feed Copilot 注册 jailbreak 时使用 `create_jailbreak_detector("Feed Copilot")` 而非直接用 `detect_jailbreak`（获得品牌化拒绝消息）

</specifics>

<deferred>
## Deferred Ideas

- 支持除 Dify 以外的 RAG 后端（PGVector、Elasticsearch）— v2，Out of Scope
- Jailbreak 检测模型可配置化（允许传入不同 model name）— Phase 6 如有需求可扩展
- tools_common 单元测试 — Phase 7（TEST-03）

</deferred>

---

*Phase: 04-packages-tools-common*
*Context gathered: 2026-03-26*
