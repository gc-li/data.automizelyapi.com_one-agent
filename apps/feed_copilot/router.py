"""Feed Copilot router aggregation — single router for Gateway registration."""
from fastapi import APIRouter

from agent_framework.routers.chat_router import create_chat_router
from agent_framework.routers.feedback_router import create_feedback_router
from agent_framework.routers.session_router import create_session_router
from feed_copilot.agent import adk_agent
from feed_copilot.configs.config import AGENT_NAME
from feed_copilot.routers.recommend_router import router as recommend_router

_PREFIX = "/feed-copilot/admin/v1"

router = APIRouter()
router.include_router(create_chat_router(prefix=_PREFIX, agent=adk_agent))
router.include_router(create_session_router(prefix=_PREFIX, app_name=AGENT_NAME))
router.include_router(create_feedback_router(prefix=_PREFIX))
router.include_router(recommend_router)
