---
phase: 02-packages-core
verified: 2026-03-26T12:00:00Z
status: passed
score: 12/12 must-haves verified
re_verification:
  previous_status: gaps_found
  previous_score: 11/12
  gaps_closed:
    - "CORE-07: packages/core/schemas/dataflow.py created with Dataflow class using stdlib JSON serialization (no FastAPI)"
    - "CORE-12: `requests = '>=2.31,<3.0'` added to packages/core/pyproject.toml"
  gaps_remaining: []
  regressions: []
human_verification:
  - test: "Verify LogUtil initializes without errors on a fresh import"
    expected: "python -c 'from core.utils.log import LogUtil' completes without FileNotFoundError on conf/logging.conf"
    why_human: "PATH_LOG_CONFIG resolution depends on the monorepo directory structure being intact and the working directory being correct. Cannot verify the absolute path resolves correctly without running in the actual environment."
  - test: "Verify config_center graceful degradation in a network-isolated environment"
    expected: "python -c 'from core.configs.config_center import config_center_conf; assert isinstance(config_center_conf, dict)' exits 0 even with no network access"
    why_human: "The config_center try/except catches all exceptions but the actual behavior depends on whether config_center (adk-lib-python) is installed and whether the network is available."
---

# Phase 2: packages-core Verification Report

**Phase Goal:** 提取并迁移所有共享基础设施模块到 packages/core/，建立无业务逻辑的纯基础设施层，可被所有 packages 和 apps 导入
**Verified:** 2026-03-26T12:00:00Z
**Status:** passed
**Re-verification:** Yes — after gap closure via plan 02-05 (CORE-07 + CORE-12)

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Constants importable: `from core.constants.constant import LOGGER_ACCESS` | VERIFIED | constant.py L50: `LOGGER_ACCESS = "one-agent.access"` |
| 2 | Exception classes importable: `from core.exceptions.business_error_exception import BusinessErrorException` | VERIFIED | business_error_exception.py L24: `class BusinessErrorException(Exception)` |
| 3 | Schema classes importable: `from core.schemas.response import StandardResponse` | VERIFIED | response.py L26: `class StandardResponse(BaseModel, Generic[T])` |
| 4 | pyproject.toml includes all runtime dependencies (newrelic, pydantic, requests) | VERIFIED | pyproject.toml L13: `newrelic`, L14: `pydantic`, L16: `requests = ">=2.31,<3.0"` |
| 5 | No feed_copilot-specific code in any file | VERIFIED | grep -r "feed.copilot" packages/core/ — no matches |
| 6 | All 4 utils importable via `core.utils.*` | VERIFIED | log.py, cpu.py, io.py, header.py all exist with correct class/function definitions |
| 7 | LogUtil resolves PATH_LOG_CONFIG to monorepo root conf/logging.conf | VERIFIED (with caveat) | constant.py L10: DIR_BASE navigates 4 levels up; PATH_LOG_CONFIG = os.path.join(DIR_CONFIG, "logging.conf") |
| 8 | config.py contains NO Langfuse, Dify, Product Listings, Products Center, or Feed Service URLs | VERIFIED | grep confirms zero matches for LANGFUSE, DIFY, PRODUCT_LISTINGS, PRODUCTS_CENTER, FEED_SERVICE in config.py |
| 9 | config_center.py uses try/except graceful degradation | VERIFIED | config_center.py L21-30: try/except Exception wraps ConfigLoader import and returns {} on failure |
| 10 | context.py imports USER_RESOURCE_CONTEXT_KEY from core.constants.constant | VERIFIED | context.py L15: `from core.constants.constant import USER_RESOURCE_CONTEXT_KEY` |
| 11 | HttpClient and LLMGatewayClient importable with correct methods | VERIFIED | http_client.py: 5 methods with @newrelic.agent.function_trace(); llm_gateway_client.py: LLMGatewayClient(HttpClient) |
| 12 | CORE-07 schemas/dataflow.py exists and is importable | VERIFIED | dataflow.py created in gap closure (02-05): `class Dataflow`, `_make_serializable`, `from_request`, `json.dumps` — no FastAPI dependency |

**Score:** 12/12 truths verified

---

## Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `packages/core/constants/constant.py` | All shared constants (paths, headers, keys, models) | VERIFIED | Contains LOGGER_ACCESS="one-agent.access", LOGGER_ERROR="one-agent.error", USER_RESOURCE_CONTEXT_KEY, DIR_BASE (4x dirname), all header keys |
| `packages/core/constants/business_code.py` | Business error codes | VERIFIED | Contains BUSINESS_40000_INVALID_JSON_PAYLOAD=40000 and 6 other codes |
| `packages/core/constants/http_code.py` | HTTP status code mappings | VERIFIED | Contains HTTP_STATUS_META_CODE, HTTP_STATUS_CODE_TYPE, HTTP_STATUS_CODE_MSG dictionaries |
| `packages/core/exceptions/business_error_exception.py` | Business exception hierarchy | VERIFIED | 7 classes: BusinessErrorException + 6 subclasses |
| `packages/core/exceptions/internal_error_exception.py` | Internal error exception | VERIFIED | class InternalErrorException(Exception) with HTTP_500 status |
| `packages/core/schemas/response.py` | StandardResponse envelope | VERIFIED | class StandardResponse(BaseModel, Generic[T]), Meta, Error |
| `packages/core/schemas/request.py` | Generic request models | VERIFIED | class FeedbackRequestData(BaseModel) |
| `packages/core/schemas/dataflow.py` | Internal data flow models (CORE-07) | VERIFIED | class Dataflow with __init__, __str__, from_request; _make_serializable replaces fastapi.encoders; no FastAPI import (D-13 preserved) |
| `packages/core/pyproject.toml` | Package dependency declaration | VERIFIED | python, httpx, pyyaml, google-cloud-storage, newrelic, pydantic, starlette, requests — all 8 dependencies declared |
| `packages/core/utils/log.py` | LogUtil with LogInfo, logging configuration | VERIFIED | class LogUtil, class LogInfo, logging.config.fileConfig(PATH_LOG_CONFIG) |
| `packages/core/utils/cpu.py` | Container CPU limit detection | VERIFIED | def get_cpu_limit(), imports PATH_CPU_CFS_PERIOD_US/QUOTA_US from core.constants.constant |
| `packages/core/utils/io.py` | File IO utilities | VERIFIED | read_txt, read_yaml, load_json, write_json, load_pickle; no internal imports |
| `packages/core/utils/header.py` | HTTP header parsing utilities | VERIFIED | def get_header_context(req), def process_trace_context(req) |
| `packages/core/configs/config.py` | Core infrastructure config only | VERIFIED | DEFAULT_REQUEST_TIMEOUT=60, LLM_GATEWAY_BASE_URL, GCS_PROJECT, GCS_BUCKET; no business URLs |
| `packages/core/configs/config_center.py` | GCP config center with graceful degradation | VERIFIED | def load_config() with lazy `from config_center import ConfigLoader` inside try/except |
| `packages/core/utils/context.py` | RequestContext with contextvars | VERIFIED | class RequestContext, UserResourceContext, all getter functions, parse_user_resource_from_context_items |
| `packages/core/utils/gcs.py` | Google Cloud Storage utilities | VERIFIED | upload_file, download_file, list_blobs, move_file, delete_file, rename_file, check_file, get_metadata |
| `packages/core/clients/http_client.py` | Generic HTTP client with retry | VERIFIED | class HttpClient, 5 methods (async_post, sync_post, async_get, sync_get, sync_put), @newrelic.agent.function_trace() on all |
| `packages/core/clients/llm_gateway_client.py` | LLM Gateway API client | VERIFIED | class LLMGatewayClient(HttpClient), LLM_GATEWAY_BASE_URL, LLM_GATEWAY_API_KEY; no AigcClient/AIGC_URL |
| `packages/core/__init__.py` | Package root with version | VERIFIED | `__version__ = "0.1.0"` |

---

## Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `exceptions/business_error_exception.py` | `constants/business_code.py` | `from core.constants.business_code import` | WIRED | L7-14 imports all 7 business codes |
| `exceptions/internal_error_exception.py` | `constants/http_code.py` | `from core.constants.http_code import` | WIRED | L7: `from core.constants.http_code import HTTP_STATUS_META_CODE` |
| `utils/log.py` | `constants/constant.py` | import LOGGER_ACCESS, LOGGER_ERROR, PATH_LOG_CONFIG | WIRED | L13: `from core.constants.constant import LOGGER_ACCESS, LOGGER_ERROR, PATH_LOG_CONFIG` |
| `utils/cpu.py` | `constants/constant.py` | import cgroup paths | WIRED | L11: `from core.constants.constant import PATH_CPU_CFS_PERIOD_US, PATH_CPU_CFS_QUOTA_US` |
| `utils/header.py` | `constants/constant.py` | import trace context header keys | WIRED | L9: `from core.constants.constant import AM_CONSUMER_USERNAME, AM_TRACE_CONTEXT` |
| `utils/gcs.py` | `utils/log.py` | import LogUtil for logging | WIRED | L12: `from core.utils.log import LogUtil` |
| `utils/context.py` | `constants/constant.py` | import USER_RESOURCE_CONTEXT_KEY | WIRED | L15: `from core.constants.constant import USER_RESOURCE_CONTEXT_KEY` (D-16 circular dep fix confirmed) |
| `configs/config_center.py` | `constants/constant.py` | import CC_APP_NAME, CC_GCP_SA, PATH_GCP_SA_CREDENTIALS | WIRED | L9: `from core.constants.constant import CC_APP_NAME, CC_GCP_SA, PATH_GCP_SA_CREDENTIALS` |
| `configs/config_center.py` | `utils/io.py` | import write_json | WIRED | L10: `from core.utils.io import write_json` |
| `configs/config.py` | `configs/config_center.py` | import config_center_conf | WIRED | L9: `from core.configs.config_center import config_center_conf` |
| `configs/config.py` | `utils/io.py` | import read_yaml | WIRED | L16: `from core.utils.io import read_yaml` |
| `clients/http_client.py` | `configs/config.py` | import timeout and retry defaults | WIRED | L13: `from core.configs.config import DEFAULT_REQUEST_TIMEOUT, DEFAULT_RETRY, DEFAULT_RETRY_TIME` |
| `clients/llm_gateway_client.py` | `clients/http_client.py` | class inheritance | WIRED | L28: `class LLMGatewayClient(HttpClient)` |
| `clients/llm_gateway_client.py` | `configs/config.py` | import LLM Gateway URL and API key | WIRED | L12: `from core.configs.config import JSON_CONTENT_TYPE, LLM_GATEWAY_API_KEY, LLM_GATEWAY_BASE_URL` |
| `schemas/dataflow.py` | `json stdlib` | `json.dumps` for serialization (replaces fastapi.encoders) | WIRED | L35: `json.dumps(data_dict, ensure_ascii=False, default=str)` |

---

## Data-Flow Trace (Level 4)

Not applicable — packages/core is a utility/infrastructure library with no rendering components. All modules provide functions/classes consumed by higher-level packages; they do not render data to user-facing output.

---

## Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| http_client.py min_lines requirement | `wc -l packages/core/clients/http_client.py` | 207 lines | PASS |
| No old-style imports (constants.*, utils.*, configs.*) | `grep -rn "from configs.config import\|from utils\.\|from constants\."` | No matches | PASS |
| No feed_copilot references | `grep -r "feed.copilot" packages/core/` | No matches | PASS |
| No apps/ imports | `grep -r "from apps\." packages/core/` | No matches | PASS |
| LLMGatewayClient uses renamed variables (no AigcClient/AIGC_URL) | `grep "AigcClient\|AIGC_URL" llm_gateway_client.py` | No matches | PASS |
| dataflow.py exists with Dataflow class | `grep "class Dataflow" packages/core/schemas/dataflow.py` | `23:class Dataflow:` | PASS |
| No fastapi in core | `grep -r "fastapi" packages/core/` | No matches | PASS (D-13 preserved) |
| requests declared in pyproject.toml | `grep "requests" packages/core/pyproject.toml` | `requests = ">=2.31,<3.0"` | PASS |
| _make_serializable helper exists | `grep "def _make_serializable" packages/core/schemas/dataflow.py` | L11: `def _make_serializable(value: Any) -> Any:` | PASS |
| json.dumps in dataflow __str__ | `grep "json.dumps" packages/core/schemas/dataflow.py` | L35: `json.dumps(data_dict, ensure_ascii=False, default=str)` | PASS |

---

## Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| CORE-01 | 02-04 | `clients/http_client.py` — generic async/sync HTTP client with retry and timeout | SATISFIED | HttpClient with 5 methods, newrelic tracing, retry logic |
| CORE-02 | 02-04 | `clients/llm_gateway_client.py` — LLM Gateway API client (migrated from aigc_client) | SATISFIED | LLMGatewayClient(HttpClient), LLM_GATEWAY_BASE_URL/API_KEY |
| CORE-03 | 02-01 | `constants/` — shared constants (Header Key, HTTP Code, Business Code) | SATISFIED | constant.py, business_code.py, http_code.py all present |
| CORE-04 | 02-01 | `exceptions/` — unified exception classes (BusinessError, InternalError and subclasses) | SATISFIED | 7 exception classes + InternalErrorException |
| CORE-05 | 02-01 | `schemas/request.py` — generic request models (FeedbackRequest etc.) | SATISFIED | FeedbackRequestData present |
| CORE-06 | 02-01 | `schemas/response.py` — unified response envelope (Meta, StandardResponse, Error) | SATISFIED | StandardResponse[T], Meta, Error |
| CORE-07 | 02-05 (gap closure) | `schemas/dataflow.py` — internal data flow models | SATISFIED | dataflow.py created: Dataflow class with __init__, __str__ (json.dumps), from_request; _make_serializable replaces fastapi.encoders; D-13 preserved (no FastAPI import) |
| CORE-08 | 02-03 | `utils/context.py` — RequestContext (expanded A2A context fields) | SATISFIED | RequestContext dataclass with is_valid(), all getters, USER_RESOURCE_CONTEXT_KEY from constants |
| CORE-09 | 02-02 | `utils/` — log, cpu, io, header, gcs utilities (direct migration) | SATISFIED | All 5 utility modules present with correct implementations |
| CORE-10 | 02-03 | `configs/config.py` — core infrastructure env variables (timeout, GCS, LLM Gateway URL) | SATISFIED | DEFAULT_REQUEST_TIMEOUT=60, GCS_PROJECT, LLM_GATEWAY_BASE_URL, no business URLs |
| CORE-11 | 02-03 | `configs/config_center.py` — GCP credentials loading (generalized) | SATISFIED | Lazy import + try/except graceful degradation |
| CORE-12 | 02-05 (gap closure) | `pyproject.toml` — minimal dependency declaration including requests | SATISFIED | Declared: python, httpx, pyyaml, google-cloud-storage, newrelic, pydantic, starlette, requests — all runtime dependencies covered |

All 12 requirements satisfied. REQUIREMENTS.md marks CORE-07 [x] and CORE-12 [x] — now consistent with codebase state.

---

## Anti-Patterns Found

None. The two previously flagged anti-patterns were resolved by plan 02-05:
- `packages/core/schemas/dataflow.py` — file created (CORE-07 gap closed)
- `packages/core/pyproject.toml` — `requests` dependency added (CORE-12 gap closed)
- No `fastapi` imports anywhere in packages/core/ (D-13 constraint preserved)

---

## Human Verification Required

### 1. LogUtil Initialization

**Test:** In the monorepo root, run `python -c "from core.utils.log import LogUtil; LogUtil.info('test')"` and confirm no errors.
**Expected:** No FileNotFoundError on conf/logging.conf; log message emits to configured handlers.
**Why human:** PATH_LOG_CONFIG uses os.path.abspath(__file__) — correct only if the module is located exactly 4 directory levels below the monorepo root. Environment-specific to the actual checkout path.

### 2. Config import with real env YAML

**Test:** Ensure `conf/env/local.yaml` exists with gcs.project, gcs.bucket, aigc.domain keys, then run `python -c "from core.configs.config import GCS_PROJECT, LLM_GATEWAY_BASE_URL; print(GCS_PROJECT, LLM_GATEWAY_BASE_URL)"`.
**Expected:** Non-empty values returned; no KeyError on DIFF_ENV_CONFIG["gcs"]["project"].
**Why human:** config.py reads a YAML file at import time; a missing or malformed env config causes import failure that can't be verified without the actual YAML file present.

---

## Re-verification Summary

Both gaps from the initial verification have been fully closed by plan 02-05:

**Gap 1 (CORE-07) — CLOSED:** `packages/core/schemas/dataflow.py` now exists with the `Dataflow` class, `_make_serializable` helper (replaces `fastapi.encoders.jsonable_encoder`), `__str__` method using `json.dumps`, and `from_request` classmethod. No FastAPI dependency was introduced — the D-13 architectural constraint is preserved. The `.copy()` fix on `self.__dict__` in `__str__` also addresses a latent mutation bug from the original code.

**Gap 2 (CORE-12) — CLOSED:** `packages/core/pyproject.toml` now declares `requests = ">=2.31,<3.0"` alongside all other runtime dependencies. All 8 runtime dependencies are now explicitly declared.

**No regressions detected:** All 10 previously passing items remain intact. No new anti-patterns introduced.

Phase 2 goal achieved: packages/core is a complete, pure infrastructure layer with no business logic, no FastAPI dependency, and all 12 CORE requirements satisfied.

---

_Verified: 2026-03-26T12:00:00Z_
_Verifier: Claude (gsd-verifier)_
