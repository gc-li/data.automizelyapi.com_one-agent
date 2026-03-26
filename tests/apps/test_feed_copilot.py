"""Integration tests for Feed Copilot HTTP routes — endpoint existence and path compatibility."""
import pytest
from unittest.mock import MagicMock
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from agent_framework.routers.chat_router import create_chat_router
from agent_framework.routers.session_router import create_session_router
from agent_framework.routers.feedback_router import create_feedback_router

_PREFIX = "/feed-copilot/admin/v1"

# Build a minimal test app with a mock ADKAgent — no real ADK/Langfuse initialization
_mock_agent = MagicMock()
_test_app = FastAPI()
_test_app.include_router(create_chat_router(prefix=_PREFIX, agent=_mock_agent))
_test_app.include_router(create_session_router(prefix=_PREFIX, app_name="feed_copilot_agent"))
_test_app.include_router(create_feedback_router(prefix=_PREFIX))


@pytest.mark.asyncio
async def test_feed_copilot_chat_endpoint_exists():
    """POST /feed-copilot/admin/v1/chat route exists (not 404)."""
    async with AsyncClient(transport=ASGITransport(app=_test_app), base_url="http://test") as client:
        response = await client.post("/feed-copilot/admin/v1/chat", json={})

    # Route exists — may return 422 (invalid body) or 400 (missing headers) but NOT 404
    assert response.status_code != 404


def test_feed_copilot_routes_backward_compatible():
    """Feed Copilot API paths remain backward compatible (per FC-02)."""
    route_paths = [route.path for route in _test_app.routes if hasattr(route, "path")]

    assert "/feed-copilot/admin/v1/chat" in route_paths
    assert "/feed-copilot/admin/v1/sessions" in route_paths
    assert "/feed-copilot/admin/v1/feedback" in route_paths
