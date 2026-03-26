# Phase 7: 集成测试与 CI - Context

**Gathered:** 2026-03-26
**Status:** Ready for planning

<domain>
## Phase Boundary

建立完整测试框架，覆盖 packages 单元测试和 apps 集成测试，配置 CI 工作流，`poetry run pytest tests/` 全部通过。

**范围（TEST-01 ~ TEST-06）：**
- `tests/packages/test_core.py` — packages/core 单元测试
- `tests/packages/test_agent_framework.py` — packages/agent-framework 单元测试
- `tests/packages/test_tools_common.py` — packages/tools-common 单元测试
- `tests/apps/test_feed_copilot.py` — Feed Copilot 集成测试（HTTP Chat）
- `tests/apps/test_gateway.py` — Gateway 路由注册测试
- `.github/workflows/pytest.yml` — CI 工作流（manual trigger only）

**不在此阶段：**
- 修改任何 packages/ 或 apps/ 业务代码
- 性能测试、压测、E2E 测试
- Test coverage for v2 requirements（Main Agent、Sub Agents）

</domain>

<decisions>
## Implementation Decisions

### Mock 策略

- **D-01:** 使用旧代码库中的配置值作为测试用配置（从 `docs/data.automizelyapi.com_feed-copilot-python-master/` 复制 env var 值），而非用 pytest-mock 完全 stub 掉外部依赖
- **D-02:** 对无法在 CI 中调用的外部服务（LLM Gateway、Dify RAG、GCP），使用 `unittest.mock.patch` 在测试级别 patch 特定调用点，配置值仍从旧代码复制
- **D-03:** `conftest.py` 放在 `tests/` 根目录，定义共享 fixtures（如测试 headers、mock env 变量）

### Coverage 范围

- **D-04:** 覆盖率目标：≥60%（与 ROADMAP.md SUCCESS CRITERIA 一致）
- **D-05:** 覆盖率统计范围：`--cov=packages`（仅 packages/ 下的 core、agent_framework、tools_common）
- **D-06:** 覆盖率排除项：
  - `packages/*/configs/` — 配置模块（依赖 env vars，运行时加载）
  - `packages/*/__init__.py` — 空导出文件
  - `packages/agent_framework/configs/langfuse.py` — 网络依赖
  - `apps/` — 不计入 packages 覆盖率目标
- **D-07:** pytest-cov 配置在 root `pyproject.toml` 的 `[tool.pytest.ini_options]` 中追加 `addopts = "--cov=packages --cov-report=term-missing"`（或在 Makefile test target 中传入）

### CI Trigger

- **D-08:** `.github/workflows/pytest.yml` 创建，但 **trigger 设为 `workflow_dispatch` only**（暂时不跑自动 CI）
- **D-09:** 工作流包含完整步骤：checkout → setup Python → install Poetry → poetry install → pytest with coverage，但只手动触发
- **D-10:** 后续升级 trigger 为 `push: branches: [main, master]` 是独立的一步，不在此 Phase 范围

### 集成测试深度

- **D-11:** `tests/packages/` 测试工具类功能：
  - `test_core.py`：测试 `core.utils.context`（RequestContext 字段、build_request_headers）、`core.utils.header`、`core.schemas`（StandardResponse 序列化）、`core.exceptions`（BusinessError 构造）
  - `test_agent_framework.py`：测试 services 的输入输出逻辑（mock ADK/Langfuse 调用）
  - `test_tools_common.py`：测试 `general_tools.detect_jailbreak`（mock LLMGatewayClient）、`ui_tools.display_followup_questions`（无外部依赖，直接测）、`knowledge_tools`（mock HTTP 调用）
- **D-12:** `tests/apps/` 测试正式 HTTP Chat 流程：
  - `test_feed_copilot.py`：使用 `httpx.AsyncClient` + FastAPI `TestClient`，对 `POST /feed-copilot/admin/v1/chat` 发起请求；mock ADK runner 返回 SSE 流；验证 headers、响应格式
  - `test_gateway.py`：测试 gateway 路由注册（所有 `/feed-copilot/admin/v1/*` 路由存在于 app.routes）
- **D-13:** 最低测试用例数：≥15 个（ROADMAP.md SUCCESS CRITERIA）；目标分布：test_core(5) + test_agent_framework(3) + test_tools_common(4) + test_feed_copilot(2) + test_gateway(2) = 16

### 测试结构

- **D-14:** 测试文件结构镜像代码结构（ROADMAP.md SUCCESS CRITERIA 4）：
  ```
  tests/
  ├── __init__.py          # 已存在
  ├── conftest.py          # 新建：共享 fixtures
  ├── packages/
  │   ├── __init__.py      # 已存在
  │   ├── test_core.py
  │   ├── test_agent_framework.py
  │   └── test_tools_common.py
  └── apps/
      ├── __init__.py      # 已存在
      ├── test_feed_copilot.py
      └── test_gateway.py
  ```
- **D-15:** `asyncio_mode = "auto"` 已在 root pyproject.toml 配置，async 测试无需额外装饰器

### Claude's Discretion

- 具体 mock patch 路径（e.g., `patch('core.clients.llm_gateway_client.LLMGatewayClient.chat')`）由执行 agent 根据代码确定
- test fixture 的具体 scope（function/session）由执行 agent 判断
- 是否在 conftest.py 设置 `PYTHONPATH` 或环境变量 monkeypatch 由执行 agent 决定

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase Requirements
- `.planning/REQUIREMENTS.md` §Integration & Testing (TEST-01 ~ TEST-06) — 6 test requirements
- `.planning/ROADMAP.md` §Phase 7 — Goal, Success Criteria, depends on Phase 6

### Existing Code to Test
- `packages/core/utils/context.py` — RequestContext, build_request_headers (primary test target)
- `packages/core/schemas/response.py` — StandardResponse, Meta (test serialization)
- `packages/core/exceptions/` — BusinessError etc. (test construction)
- `packages/tools_common/general_tools.py` — detect_jailbreak (test with mock LLM call)
- `packages/tools_common/ui_tools.py` — display_followup_questions (pure function test)
- `packages/tools_common/knowledge_tools.py` — search_knowledge_base (test with mock HTTP)
- `apps/feed_copilot/router.py` — route paths for HTTP test
- `apps/gateway/main.py` — route registration for gateway test

### Reference Config (Mock Values Source)
- `docs/data.automizelyapi.com_feed-copilot-python-master/` — old codebase, copy env var values from here for test config

### Build Config
- `pyproject.toml` §[tool.pytest.ini_options] — asyncio_mode=auto, testpaths=tests
- `pyproject.toml` §[tool.poetry.dev-dependencies] — pytest, pytest-cov, pytest-asyncio already declared

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tests/__init__.py`, `tests/packages/__init__.py`, `tests/apps/__init__.py`: 目录结构已存在，无需创建
- `pyproject.toml` `[tool.pytest.ini_options]`: asyncio_mode=auto 已配置，testpaths=["tests"] 已配置
- pytest, pytest-cov, pytest-asyncio: 已在 dev dependencies 声明

### Established Patterns
- `asyncio_mode = "auto"`: async 测试函数直接 `async def test_xxx()` 无需 `@pytest.mark.asyncio`
- D-13 pattern (Phases 2-6): `resp.model_dump()` 替代 jsonable_encoder — 测试时可直接断言 dict 结构
- 所有 packages 模块无循环导入（各 Phase 验证过）— import 测试可直接 import

### Integration Points
- `apps/feed_copilot/router.py` 暴露 `router: APIRouter` — 集成测试直接 mount 到 TestClient
- `apps/gateway/main.py` 暴露 `app: FastAPI` — gateway 路由测试直接 `app.routes` 检查
- `packages/core/configs/config.py` 依赖 env vars — 测试时需 monkeypatch 或 os.environ 注入

</code_context>

<specifics>
## Specific Ideas

- Mock 配置值来源：`docs/data.automizelyapi.com_feed-copilot-python-master/` 旧代码库中的 config 值
- CI trigger 明确为 `workflow_dispatch`（手动），不自动在 push 时触发
- apps 测试重点：**正式 HTTP Chat 端点**（POST /feed-copilot/admin/v1/chat），不是 unit-level mock
- packages 测试重点：**工具类功能**（函数行为验证），不是纯接口契约测试

</specifics>

<deferred>
## Deferred Ideas

- 自动 CI trigger（push to main）— 升级 .github/workflows/pytest.yml trigger，Phase 7 完成后单独操作
- coverage 扩展到 apps/ — v2 阶段随更多 Sub Agent 加入后考虑
- 性能测试/压测 — v2 需求范围

</deferred>

---

*Phase: 07-ci*
*Context gathered: 2026-03-26*
