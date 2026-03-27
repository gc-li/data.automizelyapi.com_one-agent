"""Returns Agent router aggregation -- single router for Gateway registration."""
from fastapi import APIRouter

from agent_framework.routers.chat_router import create_chat_router
from agent_framework.routers.feedback_router import create_feedback_router
from agent_framework.routers.session_router import create_session_router
from returns_agent.agent import adk_agent
from returns_agent.configs.config import AGENT_NAME

_PREFIX = "/returns-agent/admin/v1"

router = APIRouter()
router.include_router(create_chat_router(prefix=_PREFIX, agent=adk_agent))
router.include_router(create_session_router(prefix=_PREFIX, app_name=AGENT_NAME))
router.include_router(create_feedback_router(prefix=_PREFIX))
