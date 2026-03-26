# One Agent

> 面向商家（To B）的统一智能操作助手。基于 Multi-Agent 架构，通过自然语言交互覆盖 Tracking、Returns、Shipping 等售后产品线核心场景。

---

## 目录

- [项目概述](#项目概述)
- [架构设计](#架构设计)
- [技术选型](#技术选型)
- [项目结构](#项目结构)
- [本地开发](#本地开发)
- [环境变量](#环境变量)
- [开发规范](#开发规范)
- [测试](#测试)
- [API 参考](#api-参考)
- [协议说明](#协议说明)
- [可观测性](#可观测性)

---

## 项目概述

One Agent 是一个 **Python 后端 Monorepo**，采用 Multi-Agent 架构：

- **Main Agent**：中枢调度，负责意图识别、任务规划与路由，将请求分发到对应 Sub Agent。
- **Sub Agents**：各自承载独立业务域（如 Tracking、Returns、Shipping），可独立迭代、独立评测。
- **前端对接**：通过 **AG-UI 协议**（SSE 流式）与 CopilotKit 前端通信；通过 **A2UI 协议**驱动前端渲染自定义业务组件。

### 为什么用 Multi-Agent

| 原则 | 说明 |
|------|------|
| 业务解耦 | 各 Sub Agent 的 Prompt、Tools、业务逻辑独立迭代，避免单体 Agent 膨胀 |
| 可调试性 | 出现问题可快速定位到具体产品线，而非排查巨大的单体 Agent |
| 模型策略灵活 | 不同 Sub Agent 可选用不同模型，按任务复杂度平衡成本与性能 |
| 可扩展性 | 新增场景只需注册新 Sub Agent，不修改核心编排逻辑 |

---

## 架构设计

### 整体架构

```mermaid
graph TB
    subgraph Frontend["Frontend (CopilotKit)"]
        A["User Interface"]
    end

    subgraph Backend["Backend (This Repo)"]
        B["One Agent Service (FastAPI)"]
    end

    subgraph Core["Core Framework (Google ADK)"]
        C["Main Agent"]
        C -->|A2A| SA1["Sub Agent 1"]
        C -->|A2A| SA2["Sub Agent 2"]
        C -->|A2A| SA3["Sub Agent 3"]
        C --> D[LLM Model]
        C --> E[Tools]
        C --> F[Skills]
        C --> I[Sessions]
        C --> J[Knowledge & Memory]
    end

    subgraph Ops["Ops"]
        K[Langfuse]
        G[GKE via App Center]
    end

    subgraph External["External Systems"]
        X1[Business Services]
        X2[Code Sandbox]
        R[PGVector]
        S[LLM Gateway]
        O[Session Service]
    end

    A -->|"AG-UI + A2UI (SSE)"| B
    B --> C
    B --> K
    B --> G

    D --> S
    E -->|"API / MCP"| X1
    E -->|"Code Execution"| X2
    I --> O
    J --> R
```

### 请求链路与安全校验

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Kong as Kong API Gateway
    participant OneAgent as One Agent Service
    participant LLM Gateway
    participant Tools as Internal Tools
    participant Sandbox as Code Sandbox

    User->>Frontend: 打开聊天窗口
    Frontend->>Kong: 发送聊天请求（含 JWT）

    alt JWT 无效或过期
        Kong-->>Frontend: 401 Unauthorized
    else JWT 有效
        Kong->>OneAgent: 转发请求
        OneAgent->>OneAgent: 验证业务头部（am-organization-id 等）
        OneAgent->>LLM Gateway: Jailbreak Detection 检查

        alt 检测到越界输入
            OneAgent-->>Kong: 安全拒绝响应
        else 输入安全
            OneAgent->>LLM Gateway: 发送推理请求

            alt 需要调用 Tools
                OneAgent->>Tools: 调用内部服务（携带已验证 headers）
                Tools-->>OneAgent: 返回数据
            end

            alt 需要执行代码
                OneAgent->>OneAgent: 静态安全检查
                OneAgent->>Sandbox: 提交代码（隔离沙箱）
                Sandbox-->>OneAgent: 返回执行结果（脱敏）
            end

            OneAgent-->>Frontend: SSE 流式响应
        end
    end
```

### Multi-Agent 数据流

```mermaid
sequenceDiagram
    participant User as 前端用户
    participant FastAPI as FastAPI 应用
    participant Service as Chat Service
    participant MainAgent as Main Agent
    participant SubAgent as Sub Agent
    participant Tools as 工具函数
    participant BizAPI as 业务服务 API
    participant LLMGateway as LLM Gateway

    User->>FastAPI: POST /one-agent/admin/v1/chat
    FastAPI->>Service: 验证头部 → 注入上下文
    Service->>MainAgent: agent.run(input_data)

    loop 流式响应
        MainAgent->>LLMGateway: LLM 推理

        alt Main Agent 直接处理
            MainAgent->>Tools: 调用共享工具
            Tools->>BizAPI: HTTP API 调用
            BizAPI-->>Tools: 返回数据
            Tools-->>MainAgent: 返回结果
        else 路由到 Sub Agent
            MainAgent->>SubAgent: A2A 转发
            SubAgent->>LLMGateway: LLM 推理 + Tools 调用
            SubAgent-->>MainAgent: 返回结果
        end

        MainAgent-->>User: SSE 流式事件
    end
```

---

## 技术选型

| 模块 | 选型 | 说明 |
|------|------|------|
| **Agent 框架** | Google ADK (Python) | LLM 集成、Tools & Skills 管理、Sub Agent 支持、A2A 协议 |
| **Web 框架** | FastAPI | 异步 HTTP 服务，SSE 流式输出 |
| **包管理** | Poetry + Monorepo Workspace | 各 `apps/` 和 `packages/` 独立 `pyproject.toml`，根级统一 workspace |
| **LLM** | LLM Gateway（内部） | 统一模型路由、限流、成本控制、fallback |
| **会话管理** | Session Service（内部） | 用户级会话存储与隔离 |
| **向量数据库** | PGVector | 知识库、Memory 存储，支撑 RAG / Hybrid Search |
| **可观测性** | Langfuse | Agent Trace、Prompt 版本管理、效果评分 |
| **API 网关** | Kong | JWT 验证、业务头部校验、限流路由 |
| **部署** | GKE via App Center | CI/CD、服务发布/回滚 |
| **代码质量** | pre-commit | 统一 lint / format / type check |

### 模型策略

| Agent | 模型 | 选型理由 |
|-------|------|----------|
| Main Agent | Gemini Pro / Flash | 复杂 Tool 编排，推理能力强 |
| Sub Agents (ReAct / Workflow) | Gemini Flash / Flash-Lite | 业务逻辑相对简单，降低成本 |
| Sub Agents (CodeAct) | Gemini Pro / Claude | 代码生成与纠错需强推理 |

---

## 项目结构

本项目为 **Python Monorepo**，核心设计原则：**核心基础下沉（packages），业务逻辑上浮（apps）**。

```
data.automizelyapi.com_one-agent/
│
├── apps/
│   ├── gateway/                                    # 公共 HTTP 入口（薄层）
│   │   ├── main.py                                 # FastAPI 入口，注册各 Agent 路由
│   │   ├── initialize.py                           # 中间件、全局异常、启动初始化
│   │   ├── middleware/                              # 鉴权、CORS、日志等公共中间件
│   │   ├── configs/
│   │   │   ├── gunicorn.py
│   │   │   └── newrelic.py
│   │   └── pyproject.toml
│   │
│   ├── sub-agent-1/                                # Sub Agent 1（占位符）
│   │   ├── agent.py                                # ADK Agent 定义（root agent + tools 注册）
│   │   ├── router.py                               # 该 Agent 专属路由
│   │   ├── services/                               # 专属业务逻辑
│   │   ├── tools/                                  # Agent 工具集
│   │   ├── prompts/                                # Agent Instruction（Markdown 文件）
│   │   └── pyproject.toml
│   │
│   ├── sub-agent-2/                                # Sub Agent 2（占位符，结构同上）
│   └── sub-agent-3/                                # Sub Agent 3（占位符，结构同上）
│
├── packages/
│   ├── core/                                       # 基础设施层（所有模块共享）
│   │   ├── clients/
│   │   │   ├── http_client.py                      # 通用 HTTP 客户端
│   │   │   └── aigc_client.py                      # LLM Gateway 客户端
│   │   ├── schemas/
│   │   │   ├── request.py                          # 统一请求模型
│   │   │   ├── response.py                         # 统一响应模型
│   │   │   └── dataflow.py                         # 内部数据流模型
│   │   ├── constants/
│   │   │   ├── constant.py                         # 公共常量（Header Key、Model 名称等）
│   │   │   ├── http_code.py
│   │   │   └── business_code.py
│   │   ├── exceptions/
│   │   │   ├── business_error_exception.py
│   │   │   └── internal_error_exception.py
│   │   ├── utils/
│   │   │   ├── context.py                          # 请求上下文
│   │   │   ├── cpu.py
│   │   │   ├── gcs.py                              # Google Cloud Storage
│   │   │   ├── header.py
│   │   │   ├── io.py
│   │   │   └── log.py
│   │   └── pyproject.toml
│   │
│   ├── agent-framework/                            # ADK 之上的封装层
│   │   ├── models/
│   │   │   └── custom_gemini.py                    # LLM 适配层
│   │   ├── plugins/
│   │   │   └── llm_cost_headers_plugin.py
│   │   ├── handlers/
│   │   │   ├── chat_handler.py                     # ADK 组装 + AG-UI 桥接
│   │   │   └── exception_handler.py
│   │   ├── services/
│   │   │   ├── chat_service.py                     # 通用 Chat 流程（校验→注入→调用→SSE）
│   │   │   ├── session_service.py
│   │   │   └── feedback_service.py
│   │   ├── routers/
│   │   │   ├── chat_router.py                      # POST /one-agent/admin/v1/chat
│   │   │   ├── session_router.py                   # GET  /one-agent/admin/v1/sessions
│   │   │   ├── feedback_router.py                  # POST /one-agent/admin/v1/feedback
│   │   │   └── whoami_router.py                    # GET  /v1/whoami
│   │   ├── configs/
│   │   │   ├── config.py
│   │   │   ├── config_center.py
│   │   │   ├── langfuse.py
│   │   │   ├── prompt.py
│   │   │   └── prompt_loader.py                    # Langfuse Prompt 加载器
│   │   └── pyproject.toml
│   │
│   └── tools-common/                               # 跨 Agent 通用工具
│       ├── general_tools.py                        # Jailbreak 检测、Followup 问题生成
│       ├── knowledge_tools.py                      # RAG / 知识库检索
│       └── pyproject.toml
│
├── conf/                                           # 环境差异化配置
│   ├── logging.conf
│   ├── newrelic.ini
│   └── env/
│       ├── local.yaml
│       ├── testing.yaml
│       ├── staging.yaml
│       └── production.yaml
│
├── cmd/
│   ├── run_server.sh                               # 启动 FastAPI 服务
│   └── run_adk.sh                                  # 启动 ADK 开发服务器
│
├── tests/                                          # 测试（镜像 apps/ + packages/ 结构）
│   ├── apps/
│   │   ├── test_sub_agent_1.py
│   │   └── test_sub_agent_2.py
│   └── packages/
│       ├── test_core.py
│       └── test_agent_framework.py
│
├── data/
├── Dockerfile
├── Makefile
├── pyproject.toml                                  # 根级 Poetry workspace 声明
└── README.md
```

### 架构约束（必须遵守）

1. **单向依赖**：`apps` 可依赖 `packages`，`packages` 不得依赖 `apps`。
2. **Sub Agent 隔离**：各 `apps/sub-agent-*` 之间**严禁代码层面互相导入**。服务间通信只能通过 HTTP / gRPC / Event Bus 进行网络级调用。
3. **packages 无状态**：`packages` 提供能力，不持有运行状态。服务配置和状态由调用方 `apps` 注入。

---

## 本地开发

### 前置条件

| 工具 | 版本要求 |
|------|----------|
| Python | >= 3.11 |
| Poetry | >= 1.8 |
| pre-commit | latest |

### 安装依赖

```bash
# 安装根级依赖（触发 workspace 所有成员安装）
poetry install

# 安装 pre-commit hooks
pre-commit install
```

### 启动服务

```bash
# 启动 FastAPI 服务（生产模式，通过 Gunicorn）
bash cmd/run_server.sh

# 启动 ADK 开发服务器（调试 Agent 流程时使用）
bash cmd/run_adk.sh
```

### 配置环境变量

复制本地配置模板并填写必要字段：

```bash
cp conf/env/local.yaml.example conf/env/local.yaml
# 编辑 conf/env/local.yaml，填写下方「环境变量」章节中的必填项
```

---

## 环境变量

所有环境配置统一放在 `conf/env/{environment}.yaml`，通过启动脚本注入。

### 必填项（本地开发）

| 变量 | 说明 |
|------|------|
| `LLM_GATEWAY_BASE_URL` | 内部 LLM Gateway 地址 |
| `LLM_GATEWAY_API_KEY` | LLM Gateway 鉴权 Key |
| `SESSION_SERVICE_URL` | 会话管理服务地址 |
| `PGVECTOR_DATABASE_URL` | PGVector 数据库连接串 |
| `LANGFUSE_HOST` | Langfuse 服务地址 |
| `LANGFUSE_PUBLIC_KEY` | Langfuse Public Key |
| `LANGFUSE_SECRET_KEY` | Langfuse Secret Key |

### 可选项

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `APP_ENV` | `local` | 运行环境（local / testing / staging / production） |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `NEWRELIC_LICENSE_KEY` | - | APM 监控（非本地环境使用） |
| `GCS_BUCKET_NAME` | - | Google Cloud Storage Bucket |

---

## 开发规范

### 代码质量

项目使用 pre-commit 统一管理代码规范，每次 `git commit` 自动触发：

```bash
# 手动运行所有检查
pre-commit run --all-files
```

### 新增 Sub Agent

按以下步骤创建新的 Sub Agent：

1. 在 `apps/` 下新建目录（如 `apps/tracking-agent/`），复制 `sub-agent-1` 目录结构。
2. 在 `apps/tracking-agent/pyproject.toml` 中声明包名和依赖（依赖 `packages/agent-framework`）。
3. 在 `apps/tracking-agent/agent.py` 中定义 ADK root agent 及 tools 注册。
4. 在 `apps/tracking-agent/router.py` 中定义专属路由，复用 `packages/agent-framework` 的 `chat_router`。
5. 在 `apps/gateway/main.py` 中注册新路由。
6. 在根级 `pyproject.toml` 的 workspace members 中添加该路径。

### Prompt 管理

- 所有 Prompt 通过 **Langfuse Prompt Management** 进行版本控制，**不硬编码在代码中**。
- 生产环境始终拉取 `production` 标签版本，支持热更新，无需重新部署。
- 本地开发可通过 `conf/env/local.yaml` 指定 Langfuse 连接，或使用 `prompts/` 目录下的本地 Markdown 文件作为 fallback。

### Tools 开发规范

- 写操作类 Tool（write / update / delete）**必须**通过 `ToolContext.request_confirmation()` 实现 Human-in-the-Loop 确认。
- 跨 Agent 复用的通用工具放在 `packages/tools-common/`，Sub Agent 专属工具放在对应 `apps/sub-agent-*/tools/`。
- 所有 Tools 调用内部服务时，必须透传已验证的业务 Headers（`am-organization-id` 等），确保数据隔离。

---

## 测试

```bash
# 运行所有测试
poetry run pytest tests/

# 运行指定模块测试
poetry run pytest tests/packages/test_agent_framework.py

# 带覆盖率报告
poetry run pytest tests/ --cov=packages --cov=apps --cov-report=term-missing
```

### 评测指标

| 维度 | 指标 | 目标 |
|------|------|------|
| 任务完成率 | 用户意图被正确解决的比例 | ≥ 90% |
| Tool 调用准确率 | Agent 选择正确 Tool 的比例 | ≥ 90% |
| TTFT（首 Token 延迟） | P95 | ≤ 5s |
| 端到端延迟 | P95 | ≤ 60s |
| 用户满意度 | Feedback 评分 | ≥ 0.7 |
| 安全性 | 越权访问事件 | 0 |

---

## API 参考

### Chat

**`POST /one-agent/admin/v1/chat`**

- Content-Type: `application/json`
- Response-Type: `text/event-stream`（AG-UI SSE 协议）

**Request Body**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `thread_id` | `string` | 是 | 对话线程 ID |
| `run_id` | `string` | 是 | Agent 执行 ID |
| `messages` | `Message[]` | 是 | 会话消息记录（支持多模态） |
| `context` | `Context[]` | 否 | 额外上下文（页面位置、资源 ID 等） |
| `state` | `any` | 否 | 会话中间状态 |
| `tools` | `Tool[]` | 否 | 对 Agent 可用的前端工具列表 |
| `forwarded_props` | `any` | 否 | 转发给 Agent 的其他属性 |

**Request 示例**

```json
{
    "thread_id": "thread_123",
    "run_id": "run_123",
    "messages": [
        {
            "id": "msg_123",
            "role": "user",
            "content": "帮我查一下这个包裹的最新物流状态"
        }
    ],
    "context": [
        {
            "description": "user_resource_context",
            "value": "{\"page\":\"tracking_shipments\",\"resource\":\"shipment\",\"resource_ids\":[\"ship_001\"],\"operation\":\"view\"}"
        }
    ],
    "state": null,
    "tools": [],
    "forwarded_props": null
}
```

**SSE Response 事件类型**

| 类别 | 事件名 | 说明 |
|------|--------|------|
| Lifecycle | `RUN_STARTED` | Agent 运行开始 |
| Lifecycle | `RUN_FINISHED` | Agent 运行成功完成 |
| Lifecycle | `RUN_ERROR` | Agent 运行失败 |
| Lifecycle | `STEP_STARTED` / `STEP_FINISHED` | 步骤边界 |
| Tool Call | `TOOL_CALL_START` | 工具调用开始 |
| Tool Call | `TOOL_CALL_ARGS` | 工具调用参数 |
| Tool Call | `TOOL_CALL_END` | 工具调用结束 |
| Tool Call | `TOOL_CALL_RESULT` | 工具调用结果 |
| Text | `TEXT_MESSAGE_START` | 文本消息开始 |
| Text | `TEXT_MESSAGE_CONTENT` | 文本消息内容（增量流式） |
| Text | `TEXT_MESSAGE_END` | 文本消息结束 |
| Special | `CUSTOM` | 自定义事件（A2UI 组件渲染等） |

### Sessions

**`GET /one-agent/admin/v1/sessions`** — 获取会话列表

### Feedback

**`POST /one-agent/admin/v1/feedback`** — 提交 Agent 回复评分

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `thread_id` | `string` | 是 | 对话线程 ID |
| `run_id` | `string` | 是 | Agent 执行 ID |
| `score` | `float` | 是 | 评分（0.0 ~ 1.0） |
| `comment` | `string` | 否 | 评论 |

### Whoami

**`GET /v1/whoami`** — 健康检查 / 身份验证

---

## 协议说明

### AG-UI 协议

Agent 与前端之间的数据交换协议，基于 SSE 实现流式输出。前端使用 CopilotKit 消费此协议。

- 规范文档：https://docs.ag-ui.com/introduction

### A2A 协议

Main Agent 与 Sub Agents 之间的任务路由与结果回传协议，基于 Google ADK 实现。

### A2UI 协议

Agent 主动驱动前端渲染自定义 UI 组件（业务卡片、图表、表单等）。通过 AG-UI `CUSTOM` 事件携带结构化数据，前端匹配预注册组件进行渲染。

- 规范文档：https://a2ui.org/

---

## 可观测性

所有 Agent 执行链路通过 **Langfuse** 进行追踪：

- **Tracing**：完整记录 Main Agent → Sub Agent → Tools 的调用链路
- **Prompt 版本管理**：生产 Prompt 变更记录与回滚
- **Evaluation**：基于 LLM-as-a-Judge 的自动化效果评估
- **Feedback 关联**：用户 Feedback 与 Trace 关联，支持效果分析

Langfuse 文档：https://langfuse.com/

---

## 参考文档

- [Google ADK 文档](https://google.github.io/adk-docs/)
- [AG-UI 协议规范](https://docs.ag-ui.com/introduction)
- [A2UI 协议规范](https://a2ui.org/)
- [Langfuse 文档](https://langfuse.com/)
