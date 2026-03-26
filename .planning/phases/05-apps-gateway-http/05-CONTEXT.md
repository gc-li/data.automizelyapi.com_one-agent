# Phase 5: apps/gateway 公共 HTTP 入口 - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

创建薄层 HTTP Gateway（`apps/gateway/`），注册所有 Sub Agent 路由，添加公共中间件（CORS、请求日志），处理启动初始化（NewRelic、GCP SA 凭据），提供 Gunicorn 生产部署配置。

**范围：** GW-01 ~ GW-05：`main.py`、`initialize.py`、`middleware/`、`configs/gunicorn.py`、`pyproject.toml`（已存在）。

**不在此阶段：**
- `apps/feed-copilot/` 路由注册 — Phase 6 完成后由 Phase 6 在 gateway 注册
- Main Agent 路由层 — Out of Scope（PROJECT.md 明确）
- 业务逻辑 — Gateway 是纯薄层，无任何业务处理

</domain>

<decisions>
## Implementation Decisions

### App Startup & initialize.py (GW-02)

- **D-01:** `initialize.py` 声明两个函数：`init_newrelic()` 和 `init_dependents()`，与旧代码 MIGRATE_ADAPT（更新导入路径到 `core.*`）
- **D-02:** 两个初始化函数从 **Gunicorn `on_starting` hook** 调用，而非 FastAPI `@app.on_event("startup")`。在 `configs/gunicorn.py` 中：`def on_starting(server): init_newrelic(); init_dependents()`
- **D-03:** `init_dependents()` 使用 try/except 降级（D-19 模式，Phase 2），失败时记录日志不抛出
- **D-04:** `init_newrelic()` 读取 `ENV_NEW_RELIC_LICENSE_KEY` 环境变量，使用 `ENV_NEWRELIC_CONFIG_PATH` / `PATH_NEWRELIC_CONFIG` 常量（来自 `core.constants.constant`）

[auto] App Startup — Q: "Where to call initialize.py?" → Selected: "gunicorn on_starting hook" (mirrors old code pattern — MIGRATE_ADAPT)

### CORS Middleware (GW-03)

- **D-05:** 使用 `fastapi.middleware.cors.CORSMiddleware`，配置：`allow_origins=["*"]`、`allow_methods=["*"]`、`allow_headers=["*"]`、`allow_credentials=False`
- **D-06:** CORS 中间件在 `main.py` 中通过 `app.add_middleware()` 注册

[auto] CORS — Q: "Which origins to allow?" → Selected: "allow_origins=['*'], allow_methods=['*'], allow_headers=['*']" (recommended for internal API backend)

### Request Logging Middleware (GW-03)

- **D-07:** 自定义 `RequestLoggingMiddleware`，继承 `starlette.middleware.base.BaseHTTPMiddleware`，放在 `apps/gateway/middleware/logging.py`
- **D-08:** 每次请求记录：`method`、`path`、`status_code`、`elapsed_ms`，使用 `core.utils.log.LogUtil.info()`
- **D-09:** `apps/gateway/middleware/__init__.py` 导出 `RequestLoggingMiddleware`

[auto] Request Logging — Q: "What to log?" → Selected: "BaseHTTPMiddleware logging method + path + status_code + elapsed_ms via LogUtil" (standard access log pattern with existing tooling)

### Startup Log (GW-01)

- **D-10:** FastAPI `@app.on_event("startup")` 记录 Gateway 级别基础设施配置：`APP_ENV`、`GCS_PROJECT`、`GCS_BUCKET`、`LLM_GATEWAY_BASE_URL`，均来自 `core.configs.config`
- **D-11:** Sub Agent 级别配置（DIFY URLs、LANGFUSE 等）不在 Gateway 日志中打印，由各 Sub Agent 自己的 startup log 负责

[auto] Startup Log — Q: "What config values to log?" → Selected: "Core infrastructure values only: APP_ENV, GCS_PROJECT, GCS_BUCKET, LLM_GATEWAY_BASE_URL" (gateway owns only its layer; sub-agent configs stay in their apps)

### Router Registration (GW-01)

- **D-12:** Phase 5 中 `main.py` 仅注册 **`health_router`**（`agent_framework.routers.health_router.router` 单例），满足 SC-2（`GET /v1/whoami` 返回 200）
- **D-13:** Feed Copilot 路由注册在 **Phase 6** 完成，届时由 Phase 6 在 `main.py` 中添加 `app.include_router(feed_copilot_router)`。Phase 5 的 main.py 中可以留一个注释占位符

[auto] Router Registration — Q: "Which routers in Phase 5?" → Selected: "health_router only (singleton from agent_framework.routers.health_router)" (feed-copilot router registration is Phase 6 scope)

### Gunicorn Config (GW-04)

- **D-14:** MIGRATE_ADAPT：从旧 `configs/gunicorn.py` 迁移到 `apps/gateway/configs/gunicorn.py`，更新导入路径（`from gateway.initialize import init_dependents, init_newrelic`），`proc_name` 更新为 `"one-agent-gateway"`
- **D-15:** `workers = 2`（保留旧值），`worker_class = "uvicorn.workers.UvicornWorker"`，`threads = 4`，`timeout = 600`，`graceful_timeout = 300`

### Gateway pyproject.toml (GW-05)

- **D-16:** `apps/gateway/pyproject.toml` 已存在，依赖完整（`one-agent-framework`、`fastapi`、`uvicorn`、`gunicorn`），无需修改

### Claude's Discretion

- `middleware/` 目录结构：只有 `logging.py` + `__init__.py`，还是合并到 `main.py` — Claude 决定（推荐：独立文件，保持 main.py 整洁）
- `configs/gunicorn.py` 中是否保留所有注释 — Claude 决定（推荐：保留关键配置注释，删除冗余注释以减少文件大小）
- `gateway/__init__.py` 是否导出任何内容 — Claude 决定（推荐：空文件即可）

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 旧代码库（迁移源）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/main.py` — 旧 FastAPI 入口（MIGRATE_ADAPT：去掉旧业务路由，保留结构）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/initialize.py` — 旧 initialize.py（MIGRATE_ADAPT：更新导入路径到 `core.*`）
- `docs/data.automizelyapi.com_feed-copilot-python-master/app/configs/gunicorn.py` — 旧 Gunicorn 配置（MIGRATE_ADAPT：更新 import + proc_name）

### 当前项目依赖
- `apps/gateway/pyproject.toml` — 已存在的包配置（依赖 one-agent-framework、fastapi、uvicorn、gunicorn）
- `packages/agent_framework/routers/health_router.py` — `router` 单例（Phase 5 唯一注册的路由）
- `packages/core/configs/config.py` — `APP_ENV`、`GCS_PROJECT`、`GCS_BUCKET`、`LLM_GATEWAY_BASE_URL` 用于 startup log
- `packages/core/utils/log.py` — `LogUtil` 用于 middleware 日志
- `packages/core/constants/constant.py` — `ENV_NEW_RELIC_LICENSE_KEY`、`ENV_NEWRELIC_CONFIG_PATH`、`PATH_NEWRELIC_CONFIG`、`COMMAND_GCLOUD_SDK_LOGIN_SA`

### 需求文档
- `.planning/REQUIREMENTS.md` §GW-01 ~ GW-05 — 验收标准（含 Success Criteria）

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `agent_framework.routers.health_router.router` — 已就绪的 `/v1/whoami` 端点，直接 `include_router` 即可
- `core.utils.log.LogUtil` — 统一日志工具，middleware 和 startup log 使用
- `core.configs.config` — 核心配置值（APP_ENV、GCS_PROJECT、GCS_BUCKET、LLM_GATEWAY_BASE_URL）
- `core.constants.constant` — NewRelic 相关常量已存在（MIGRATE_AS_IS 自旧代码库）
- `core.configs.config_center` — `load_config` + `write_gcp_sa_credentials`（initialize.py 依赖）

### Established Patterns (from Phase 1-4)
- 惰性加载 + try/except 降级（D-19 Phase 2 模式）— `init_dependents()` 遵循此模式
- Flat layout：模块文件直接在 `apps/gateway/` 或 `apps/gateway/middleware/`、`apps/gateway/configs/` 下
- `__init__.py` 仅做公开导出，不含业务逻辑

### Integration Points
- `apps/gateway/main.py` 是 uvicorn/gunicorn 的入口 WSGI app（`apps.gateway.main:app`）
- Phase 6 将在 `main.py` 中添加 feed-copilot 路由：`from feed_copilot.router import router as feed_copilot_router; app.include_router(feed_copilot_router)`
- `cmd/run_server.sh` 应引用 `apps.gateway.main:app`（Phase 1 已创建，可能需要确认）

</code_context>

<specifics>
## Specific Ideas

- `main.py` 应极简：仅 `FastAPI()` 实例、`add_middleware()` 两次（CORS + logging）、`include_router()` 一次（health），加 `@app.on_event("startup")` 打印配置
- `initialize.py` 中 `init_dependents()` 需要 try/except 包裹 `subprocess.run(COMMAND_GCLOUD_SDK_LOGIN_SA)`，失败仅记录 error 不抛出（D-03）
- gunicorn.py `bind` 端口使用 `os.environ.get("SERVER_PORT", "9080")`（对齐 SC-1 端口）

</specifics>

<deferred>
## Deferred Ideas

- Feed Copilot 路由注册 — Phase 6 完成后在 `main.py` 中添加
- Main Agent 路由层 — Out of Scope（PROJECT.md 明确）
- Rate limiting / Auth 中间件 — 由 Kong API Gateway 处理（Out of Scope，运维负责）
- 更细粒度 CORS origin 白名单 — 当前 `*` 适合内部 API，生产安全收紧由运维决定

</deferred>

---

*Phase: 05-apps-gateway-http*
*Context gathered: 2026-03-26*
