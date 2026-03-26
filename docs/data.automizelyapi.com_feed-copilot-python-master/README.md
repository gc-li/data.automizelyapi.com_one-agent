# data.automizelyapi.com_feed-copilot-python

## Introduction
This repository serves the backend APIs of the [Feed Copilot](https://www.notion.so/automizely/Feed-Copilot-2a39d972864f80a887d5f0fb0e67c036) project.

## Architecture Overview

```mermaid
graph TB
    subgraph "Frontend"
        A[User Interface]
    end

    subgraph "Backend"
        B[Agent Service]
    end

    subgraph "Core Framework"
        C["Google ADK<br>(ReAct)"]
        C -->|A2A| F["Sub Agents 🚧"]
        C --> D[Model]
        C --> E[Tools]
        C --> I[Sessions & Memory]
        C --> J["Knowledge"]
    end

    subgraph "Ops"
        K[Langfuse]
        K --> L[Tracing]
        K --> M[Prompt Management]
        K --> N["Evaluation"]
        G[GKE]
        G --> H[Deployment]
        G --> P[Logging]
    end

    subgraph Bsz["External Systems"]
        X[Feed Listing Service]
        R[RAG Engine]
        S[LLM Gateway]
        O[Spanner Database]
    end

    A -->|AG-UI| B
    B --> C
    B --> K
    B --> G
    D -->|gemini-2.5-flash| S
    E -->|API/MCP| X
    I --> O
    J --> R

    %% Style Definitions
    classDef frontend fill:#e1f5fe
    classDef backend fill:#f3e5f5
    classDef framework fill:#e8f5e8
    classDef observability fill:#fff3e0
    classDef internal fill:#e3f2fd

    class A frontend
    class B backend
    class C,D,E,F,I,J framework
    class K,L,M,N,G,H,P observability
    class X,R,S,O internal
```

## Local Development

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `AM_API_KEY` | Yes | AfterShip API key for authenticating LLM Gateway requests |
| `LANGFUSE_SECRET_KEY` | No | Langfuse secret key (overrides config center value) |
| `LANGFUSE_PUBLIC_KEY` | No | Langfuse public key (overrides config center value) |

> **Priority**: environment variable → config center. If an env var is set it takes precedence over the config center value.

### Start the server

```bash
AM_API_KEY=xxx LANGFUSE_SECRET_KEY=yyy bash cmd/run_server.sh
```

Or export variables first:

```bash
export AM_API_KEY=xxx
export LANGFUSE_SECRET_KEY=yyy
export LANGFUSE_PUBLIC_KEY=zzz
bash cmd/run_server.sh
```

To use a custom port (default is `9080`):

```bash
AM_API_KEY=xxx LANGFUSE_SECRET_KEY=yyy bash cmd/run_server.sh --port 9081
```

### ADK Debug Mode

Start the [ADK Web UI](https://google.github.io/adk-docs/get-started/debug/) for interactive debugging (default port: `8000`):

```bash
AM_API_KEY=xxx LANGFUSE_SECRET_KEY=yyy bash cmd/run_adk.sh
```

To use a custom port:

```bash
AM_API_KEY=xxx LANGFUSE_SECRET_KEY=yyy bash cmd/run_adk.sh --port 8080
```

Then open `http://localhost:8000` in your browser to access the ADK debug UI.

#### Default Headers for ADK Debug Mode

The agent relies on HTTP request headers (e.g. `am-organization-id`) that are normally injected by the frontend. In ADK debug mode these headers are absent, so you can supply default values via a `.env.adk` file:

```bash
cp .env.adk.sample .env.adk
# then fill in your values
```

| Variable | Corresponding Header |
|---|---|
| `DEV_ORGANIZATION_ID` | `am-organization-id` |
| `DEV_CHANNEL_KEY` | `am-channel-key` |
| `DEV_CHANNEL_PLATFORM` | `am-channel-platform` |
| `DEV_SOURCE_STORE_KEY` | `am-app-key` |
| `DEV_SOURCE_PLATFORM` | `am-app-platform` |
| `DEV_ACCOUNT_ID` | `am-account-id` |
| `DEV_AUTHORIZATION` | `authorization` |

`.env.adk` is git-ignored and only loaded by `cmd/run_adk.sh`.

## API Endpoints

### Chat Service
- `POST /feed-copilot/admin/v1/chat` - Main chat endpoint for user-agent interactions

### Session Service
- `GET /feed-copilot/admin/v1/sessions` - Endpoint for listing all sessions
- `GET /feed-copilot/admin/v1/sessions/{session_id}/events` - Endpoint for retrieving events of a specific session

### Recommend Service
- `POST /feed-copilot/admin/v1/recommend-attributes` - Endpoint for recommending attribute values for product listings

### Feedback Service
- `POST /feed-copilot/admin/v1/feedback` - Endpoint for submitting user feedback

### Health Check
- `GET /v1/whoami` - Service health check endpoint

## Project Structure

```
.
├── app/
│   ├── main.py                 # Application entry point with AG-UI integration
│   ├── initialize.py           # App initialization (middleware, routers, handlers)
│   ├── clients/
│   │   ├── aigc_client.py      # AIGC/LLM gateway client
│   │   └── http_client.py      # HTTP client utilities
│   ├── configs/
│   │   ├── config.py           # App config and environment settings
│   │   ├── config_center.py    # Remote config center integration
│   │   ├── gunicorn.py         # Gunicorn server configuration
│   │   ├── langfuse.py         # Langfuse observability config
│   │   ├── prompt.py           # Prompt data models
│   │   ├── prompt_loader.py    # Langfuse prompt loader
│   │   └── prompts/            # Local fallback prompt files (Markdown)
│   ├── constants/
│   │   ├── business_code.py    # Business error codes
│   │   ├── constant.py         # App-wide constants
│   │   └── http_code.py        # HTTP status codes
│   ├── exceptions/
│   │   ├── business_error_exception.py
│   │   └── internal_error_exception.py
│   ├── feed_copilot/
│   │   └── agent.py            # ADK agent definition (root agent + tools)
│   ├── handlers/
│   │   ├── chat_handler.py     # ADK agent handler with session management
│   │   └── exception_handler.py
│   ├── models/
│   │   └── custom_gemini.py    # Custom Gemini model wrapper
│   ├── plugins/
│   │   └── llm_cost_headers_plugin.py  # ADK plugin to forward LLM cost headers
│   ├── routers/
│   │   ├── chat_router.py      # Chat endpoints
│   │   ├── feedback_router.py  # Feedback endpoints
│   │   ├── recommend_router.py # Recommend-attributes endpoints
│   │   ├── session_router.py   # Session management endpoints
│   │   └── whoami_router.py    # Health check endpoint
│   ├── schemas/
│   │   ├── dataflow.py         # Internal dataflow models
│   │   ├── request.py          # API request schemas
│   │   └── response.py         # API response schemas
│   ├── services/
│   │   ├── chat_service.py
│   │   ├── feedback_service.py
│   │   ├── recommend_service.py
│   │   └── session_service.py
│   ├── tools/
│   │   ├── base_query.py                       # Shared query base class
│   │   ├── feed_events_tools.py                # Feed events tools
│   │   ├── general_tools.py                    # General-purpose tools
│   │   ├── helpers.py                          # Tool helper utilities
│   │   ├── knowledge_tools.py                  # RAG / knowledge-base tools
│   │   ├── plan_tools.py                       # Planning tools
│   │   ├── product_listing_recommend_tools.py  # Attribute recommendation tools
│   │   ├── product_listing_task_tools.py       # Task management tools
│   │   ├── product_listing_tools.py            # Core product listing tools
│   │   ├── product_listing_update_tools.py     # Product listing update tools
│   │   ├── products_center_tools.py            # Products center read tools
│   │   └── products_center_update_tools.py     # Products center write tools
│   └── utils/
│       ├── context.py          # Request context helpers
│       ├── cpu.py              # CPU/worker utilities
│       ├── gcs.py              # Google Cloud Storage helpers
│       ├── header.py           # HTTP header utilities
│       ├── io.py               # I/O utilities
│       └── log.py              # Logging setup
├── cmd/
│   ├── run_server.sh           # Start the FastAPI server via Gunicorn
│   └── run_adk.sh              # Start the ADK debug UI
└── conf/
    ├── logging.conf            # Python logging configuration
    ├── newrelic.ini            # New Relic APM configuration
    └── env/                    # Per-environment YAML config files
        ├── local.yaml
        ├── testing.yaml
        ├── testing-incy.yaml
        ├── staging.yaml
        └── production.yaml
```
