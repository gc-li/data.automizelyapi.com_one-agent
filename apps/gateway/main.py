"""One Agent Gateway — public HTTP entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_framework.routers.health_router import router as health_router
from feed_copilot.router import router as feed_copilot_router
from gateway.middleware import RequestLoggingMiddleware
from returns_agent.router import router as returns_agent_router

app = FastAPI()

# CORS middleware — per D-05, D-06
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,
)

# Request logging middleware — per D-07
app.add_middleware(RequestLoggingMiddleware)

# Routers — per D-12
app.include_router(health_router)
app.include_router(feed_copilot_router)
app.include_router(returns_agent_router)


@app.on_event("startup")
async def startup_log():
    """Log core infrastructure config values at startup — per D-10, D-11."""
    from core.configs.config import APP_ENV, GCS_BUCKET, GCS_PROJECT, LLM_GATEWAY_BASE_URL
    from core.utils.log import LogUtil

    LogUtil.info(
        "App started: APP_ENV={}, GCS_PROJECT={}, GCS_BUCKET={}, "
        "LLM_GATEWAY_BASE_URL={}".format(
            APP_ENV,
            GCS_PROJECT,
            GCS_BUCKET,
            LLM_GATEWAY_BASE_URL,
        )
    )
